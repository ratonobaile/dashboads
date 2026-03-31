import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(page_title="Projeto E-noé", layout="wide")
st.title("📊 Projeto E-noé - Dados Meteorológicos")


file_path = "weather.csv"
df = pd.read_csv(file_path)


df.columns = [c.strip().lower().replace(",", "").replace(" ", "_") for c in df.columns]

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

def plot_line(xlabels, y1, y2, label1, label2, title):
    pos = np.arange(len(xlabels))
    fig, ax = plt.subplots(figsize=(10, 4.8))

    ax.plot(pos, y1, linewidth=2.2, label=label1)
    ax.plot(pos, y2, linewidth=2.2, label=label2)

    idx = np.linspace(0, len(xlabels) - 1, num=min(10, len(xlabels)), dtype=int)
    ax.set_xticks(pos[idx])
    ax.set_xticklabels([xlabels[i] for i in idx], rotation=20, ha='right', fontsize=9)

    ax.set_title(title, fontsize=17, fontweight='bold')
    ax.set_ylabel("Valor", fontsize=12)
    ax.grid(axis='both', linestyle='--', alpha=0.35)
    ax.legend(fontsize=10)

    fig.tight_layout()
    return fig



st.subheader("Temperatura do ar × Umidade do ar")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["current_temperature_2m"].values,
    df["current_relative_humidity_2m"].values,
    "Temperatura do ar (°C)",
    "Umidade do ar (%)",
    "Temperatura × Umidade"
))


st.subheader("Umidade × Chuva Real")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["current_relative_humidity_2m"].values,
    df["current_rain"].values,
    "Umidade do ar (%)",
    "Chuva real (mm/h)",
    "Umidade do ar × Chuva real"
))


st.subheader("Precipitação × Chuva contínua")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["current_precipitation"].values,
    df["current_rain"].values,
    "Precipitação (mm/h)",
    "Chuva contínua (mm/h)",
    "Precipitação × Chuva contínua"
))
