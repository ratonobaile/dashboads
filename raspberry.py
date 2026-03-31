import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np


st.set_page_config(page_title="Projeto E-noé", layout="wide")
st.title("📊 Projeto E-noé")

file_path = "raspberry_info.csv"
df = pd.read_csv(file_path)

df.columns = [c.strip().lower().replace(",", "").replace(" ", "_") for c in df.columns]
col_map = {}
for c in df.columns:
    if "epoch" in c:
        col_map[c] = "epoch"
    elif "cpu_temperature" in c or "cputemperature" in c:
        col_map[c] = "cpu_temp"
    elif "cpu_usage" in c or "cpuusage" in c:
        col_map[c] = "cpu_usage"
    elif "ram_usage" in c or "ramusage" in c:
        col_map[c] = "ram_usage"
    elif "storage_usage" in c or "storageusage" in c:
        col_map[c] = "storage_usage"
df = df.rename(columns=col_map)


for col in ["epoch", "cpu_temp", "cpu_usage", "ram_usage", "storage_usage"]:
    df[col] = (
        df[col]
        .astype(str)
        .str.replace(",", ".", regex=False)
        .astype(float)
    )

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

   
    ax.plot(pos, y1, linewidth=2.5, label=label1)
    ax.plot(pos, y2, linewidth=2.5, label=label2)

    idx = np.linspace(0, len(xlabels) - 1, num=min(10, len(xlabels)), dtype=int)
    ax.set_xticks(pos[idx])
    ax.set_xticklabels([xlabels[i] for i in idx], rotation=20, ha='right', fontsize=9)

    ax.set_title(title, fontsize=17, fontweight='bold')
    ax.set_ylabel("Valor", fontsize=12)

    ax.grid(axis='both', linestyle='--', alpha=0.35)

    for spine in ax.spines.values():
        spine.set_alpha(0.3)

    ax.legend(fontsize=10)
    fig.tight_layout()
    return fig



st.subheader("CPU Usage × RAM Usage")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["cpu_usage"].values,
    df["ram_usage"].values,
    "Uso de CPU (%)",
    "Uso de RAM (%)",
    "Comparação: CPU × RAM"
))


st.subheader("CPU Temperature × Storage Usage")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["cpu_temp"].values,
    df["storage_usage"].values,
    "Temperatura da CPU (°C)",
    "Uso de Armazenamento (%)",
    "Temperatura da CPU × Armazenamento"
))

st.subheader("RAM Usage × CPU Temperature")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["ram_usage"].values,
    df["cpu_temp"].values,
    "Uso de RAM (%)",
    "Temperatura da CPU (°C)",
    "RAM × Temperatura da CPU"
))


st.subheader("Storage Usage × Epoch")
st.pyplot(plot_line(
    df["epoch_str"].tolist(),
    df["storage_usage"].values,
    df["epoch"].values,
    "Uso de Armazenamento (%)",
    "Tempo (Epoch)",
    "Armazenamento × Tempo"
))


