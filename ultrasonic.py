import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


st.set_page_config(page_title="Projeto E-noé", layout="wide")
st.title("📊 Projeto E-noé — Ultrassônico")


file_path = "ultrasonic.csv"
df = pd.read_csv(file_path)


df.columns = [c.strip().lower().replace(",", "").replace(" ", "_") for c in df.columns]

if "epoch" not in df.columns or "distance_mm" not in df.columns:
    st.error("Erro: o arquivo precisa ter 'epoch' e 'distance_mm'.")
    st.stop()



df["epoch"] = df["epoch"].astype(float)
df["distance_mm"] = df["distance_mm"].astype(float)


def epoch_to_datetime(x):
    try:
        if x > 1e15:
            return pd.to_datetime(x, unit="ns")
        elif x > 1e12:
            return pd.to_datetime(x, unit="us")
        elif x > 1e9:
            return pd.to_datetime(x, unit="ms")
        else:
            return pd.to_datetime(x, unit="s")
    except:
        return pd.NaT

df["epoch_readable"] = df["epoch"].apply(epoch_to_datetime)
df["epoch_str"] = df["epoch_readable"].dt.strftime("%d/%m %H:%M:%S")



media_geral = df["distance_mm"].mean()
df["media_geral"] = media_geral



def plot_line(xlabels, y1, y2, label1, label2, title):
    pos = np.arange(len(xlabels))

    fig, ax = plt.subplots(figsize=(10, 4.8))

    ax.plot(pos, y1, linewidth=2, label=label1)
    ax.plot(pos, y2, linewidth=2, label=label2)

    idx = np.linspace(0, len(xlabels) - 1, num=min(10, len(xlabels)), dtype=int)
    ax.set_xticks(pos[idx])
    ax.set_xticklabels([xlabels[i] for i in idx], rotation=20, ha='right', fontsize=9)

    ax.set_title(title, fontsize=15, fontweight='bold')
    ax.set_ylabel("Valor (mm)")
    ax.grid(axis='both', linestyle='--', alpha=0.5)
    ax.legend()
    fig.tight_layout()
    return fig



st.subheader("📊 Distância Real × Média Geral")

fig = plot_line(
    df["epoch_str"].tolist(),
    df["distance_mm"].values,
    df["media_geral"].values,
    "Distância Real (mm)",
    "Média Geral (mm)",
    "Comparação: Distância Real × Média Geral"
)

st.pyplot(fig)

