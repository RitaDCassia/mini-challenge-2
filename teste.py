import json
import pandas as pd
import altair as alt

alt.data_transformers.disable_max_rows()
alt.renderers.enable("browser")
#LEITURA

def load_graph(path, dataset_name):
    with open(path) as f:
        data = json.load(f)
    data["dataset"] = dataset_name
    return data

trout = load_graph(r"MC2_release\TROUT.json", "TROUT")
filah = load_graph(r"MC2_release\FILAH.json", "FILAH")
journalist = load_graph(r"MC2_release\journalist.json", "JOURNALIST")

graphs = [trout, filah, journalist]

def extract_tables(graph):
    dataset = graph["dataset"]
    nodes = graph["nodes"]
    links = graph["links"]

    meetings = []
    decisions = []
    topics = []
    participation = []
    meeting_decision = []
    decision_topic = []

    # -------------------
    # Nodes
    # -------------------
    for n in nodes:
        node_type = n.get("type")

        if node_type == "meeting":
            meetings.append({
                "reuniao_id": n["id"],
                "data": n.get("date"),
                "dataset": dataset
            })

        elif node_type == "plan":
            decisions.append({
                "decisao_id": n["id"],
                "descricao": n.get("long_title"),
                "tipo": n.get("plan_type"),
                "dataset": dataset
            })

        elif node_type == "topic":
            topics.append({
                "tema_id": n["id"],
                "descricao": n.get("long_topic"),
                "dataset": dataset
            })

    # -------------------
    # Links
    # -------------------
    for l in links:
        role = l.get("role")

        if role == "participant":

            industry_value = l.get("industry")

            if isinstance(industry_value, list):
                industry = ",".join(industry_value)
            elif isinstance(industry_value, str):
                industry = industry_value
            else:
                industry = ""

            participation.append({
                "decisao_id": l.get("source"),
                "pessoa": l.get("target"),
                "sentiment": l.get("sentiment"),
                "industry": industry,
                "dataset": dataset
            })

        elif role == "part_of":
            meeting_decision.append({
                "reuniao_id": l.get("source"),
                "decisao_id": l.get("target"),
                "dataset": dataset
            })

        elif role == "plan":
            decision_topic.append({
                "decisao_id": l.get("source"),
                "tema_id": l.get("target"),
                "dataset": dataset
            })

    return (
        pd.DataFrame(meetings),
        pd.DataFrame(decisions),
        pd.DataFrame(topics),
        pd.DataFrame(participation),
        pd.DataFrame(meeting_decision),
        pd.DataFrame(decision_topic)
    )



dfs = [extract_tables(g) for g in graphs]

meetings = pd.concat([d[0] for d in dfs], ignore_index=True)
decisions = pd.concat([d[1] for d in dfs], ignore_index=True)
topics = pd.concat([d[2] for d in dfs], ignore_index=True)
participation = pd.concat([d[3] for d in dfs], ignore_index=True)
meeting_decision = pd.concat([d[4] for d in dfs], ignore_index=True)
decision_topic = pd.concat([d[5] for d in dfs], ignore_index=True)


pessoas = participation["pessoa"].dropna().unique()
pessoas_df = pd.DataFrame({"pessoa": pessoas})


def classify_bias(row):
    ind = row["industry"]
    if "tourism" in ind:
        return 1   # FILAH
    elif "fishing" in ind:
        return -1  # TROUT
    return 0

participation["bias"] = participation.apply(classify_bias, axis=1)

person_bias = (
    participation
    .groupby(["pessoa", "dataset"])
    .agg(total_decisoes=("bias","count"),
         soma_vies=("bias","sum"))
    .reset_index()
)

person_bias["media_vies"] = person_bias["soma_vies"] / person_bias["total_decisoes"]

alt.Chart(person_bias).mark_bar().encode(
    x="pessoa:N",
    y="media_vies:Q",
    color="dataset:N",
    tooltip=["pessoa","media_vies"]
).properties(title="Tendência de viés por pessoa em cada dataset")

combined = (
    participation
    .groupby("pessoa")
    .agg(total=("bias","count"),
         soma=("bias","sum"))
    .reset_index()
)

combined["media_vies"] = combined["soma"] / combined["total"]

alt.Chart(combined).mark_bar().encode(
    x="pessoa:N",
    y="media_vies:Q",
    tooltip=["media_vies"]
).properties(title="Viés geral após combinar todos os dados")

compare = person_bias.merge(
    combined,
    on="pessoa",
    suffixes=("_dataset","_real")
)

alt.Chart(compare).mark_point().encode(
    x="media_vies_dataset:Q",
    y="media_vies_real:Q",
    color="dataset:N",
    tooltip=["pessoa"]
).properties(title="Comparação: viés percebido vs real")


person_selector = alt.selection_point(fields=["pessoa"])

alt.Chart(person_bias).mark_bar().encode(
    x="dataset:N",
    y="media_vies:Q",
    color="dataset:N"
).add_params(person_selector).transform_filter(
    person_selector
).properties(title="Mudança de comportamento por pessoa")

compare["mudanca"] = compare["media_vies_real"] - compare["media_vies_dataset"]

alt.Chart(compare).mark_bar().encode(
    x="pessoa:N",
    y="mudanca:Q",
    color="dataset:N",
    tooltip=["mudanca"]
).properties(title="Mudança de percepção após dataset completo")

filah_only = person_bias[person_bias["dataset"]=="FILAH"]

alt.Chart(filah_only).mark_bar().encode(
    x="pessoa:N",
    y="media_vies:Q",
    tooltip=["media_vies"]
).properties(title="Narrativa FILAH isolada")

alt.Chart(combined).mark_bar().encode(
    x="pessoa:N",
    y="media_vies:Q"
).properties(title="Realidade após integração")

