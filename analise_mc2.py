import json
import pandas as pd
import altair as alt

# Faz os gráficos abrirem no navegador
alt.renderers.enable("browser")

# =========================
# 1. Carregar JSONs
# =========================

def load_graph(path, dataset_name):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data["dataset"] = dataset_name
    return data

trout = load_graph("MC2_release/TROUT.json", "TROUT")
filah = load_graph("MC2_release/FILAH.json", "FILAH")
journalist = load_graph("MC2_release/journalist.json", "JOURNALIST")

graphs = [trout, filah, journalist]

# =========================
# 2. Extrair tabelas
# =========================

def extract_tables(graph):
    dataset = graph["dataset"]
    nodes = graph["nodes"]
    links = graph["links"]

    participation = []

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

    return pd.DataFrame(participation)

dfs = [extract_tables(g) for g in graphs]
participation = pd.concat(dfs, ignore_index=True)

# =========================
# 3. Criar variável de viés
# =========================

def classify_bias(row):
    ind = str(row.get("industry", ""))

    if "tourism" in ind:
        return 1
    elif "fishing" in ind:
        return -1
    return 0

participation["bias"] = participation.apply(classify_bias, axis=1)

# =========================
# 4. Score por pessoa (por dataset)
# =========================

person_bias = (
    participation
    .groupby(["pessoa", "dataset"])
    .agg(total_decisoes=("bias","count"),
         soma_vies=("bias","sum"))
    .reset_index()
)

person_bias["media_vies"] = person_bias["soma_vies"] / person_bias["total_decisoes"]

# =========================
# 5. Score combinado (realidade)
# =========================

combined = (
    participation
    .groupby("pessoa")
    .agg(total=("bias","count"),
         soma=("bias","sum"))
    .reset_index()
)

combined["media_vies"] = combined["soma"] / combined["total"]

# =========================
# 6. Comparação
# =========================

compare = person_bias.merge(
    combined,
    on="pessoa",
    suffixes=("_dataset","_real")
)

compare["mudanca"] = compare["media_vies_real"] - compare["media_vies_dataset"]

# =========================
# 7. GRÁFICOS
# =========================

# --- Viés por dataset ---
chart1 = alt.Chart(person_bias).mark_bar().encode(
    x=alt.X("pessoa:N", sort='-y', title="Pessoa"),
    y=alt.Y("media_vies:Q", title="Tendência de viés"),
    color=alt.Color("dataset:N", title="Dataset"),
    tooltip=["pessoa","media_vies","total_decisoes"]
).properties(
    width=800,
    height=400,
    title="Viés por pessoa em cada narrativa"
)

# --- Viés real ---
chart2 = alt.Chart(combined).mark_bar().encode(
    x=alt.X("pessoa:N", sort='-y'),
    y=alt.Y("media_vies:Q"),
    tooltip=["pessoa","media_vies"]
).properties(
    width=800,
    height=400,
    title="Viés real após dados completos"
)

# --- Narrativa vs realidade ---
chart3 = alt.Chart(compare).mark_point(size=120).encode(
    x=alt.X("media_vies_dataset:Q", title="Narrativa"),
    y=alt.Y("media_vies_real:Q", title="Realidade"),
    color="dataset:N",
    tooltip=["pessoa","media_vies_dataset","media_vies_real"]
).properties(
    width=600,
    height=600,
    title="Narrativa vs Realidade"
)

# --- Mudança de percepção ---
chart4 = alt.Chart(compare).mark_bar().encode(
    x=alt.X("pessoa:N", sort='-y'),
    y=alt.Y("mudanca:Q"),
    color="dataset:N",
    tooltip=["pessoa","mudanca"]
).properties(
    width=800,
    height=400,
    title="Mudança após dados completos"
)

# =========================
# 8. Dashboard
# =========================

dashboard = (chart1 & chart2) | (chart3 & chart4)
dashboard.show()