import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(page_title="Projeto E-noé", layout="wide")

# BARRA DE NAVEGAÇÃO
st.sidebar.title("📌 Navegação")
pagina = st.sidebar.selectbox(
    "Escolha o dashboard:",
    ["Raspberry", "Ultrassônico", "Clima"]
)

#  FUNÇÃO DO GRÁFICO & COM MÉDIA MÓVEL REAL
def plot_line(xlabels, original, comparativa, suavizada, label1, label2, label3, title):
    pos = np.arange(len(xlabels))
    fig, ax = plt.subplots(figsize=(10, 4.8))

   
    ax.plot(pos, original, linewidth=1.6, label=label1)

    
    ax.plot(pos, comparativa, linewidth=1.6, label=label2)

    # Média móvel linha mais grossa
    ax.plot(pos, suavizada, linewidth=3.2, linestyle="-", alpha=0.95, label=label3)

    idx = np.linspace(0, len(xlabels) - 1, num=min(12, len(xlabels)), dtype=int)
    ax.set_xticks(pos[idx])
    ax.set_xticklabels([xlabels[i] for i in idx], rotation=20, ha='right', fontsize=9)

    ax.set_title(title, fontsize=17, fontweight='bold')

    

    ax.grid(axis='both', linestyle='--', alpha=0.35)
    ax.legend()
    fig.tight_layout()
    return fig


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



# RASPBERRY 

if pagina == "Raspberry":
    st.title(" Raspberry")

    df = pd.read_csv("raspberry_info.csv")
    df.columns = [c.strip().lower().replace(",", "").replace(" ", "_") for c in df.columns]

    col_map = {}
    for c in df.columns:
        if "epoch" in c:
            col_map[c] = "epoch"
        elif "cpu_temperature" in c or "cputemperature" in c:
            col_map[c] = "cpu_temp"
        elif "cpu_usage" in c:
            col_map[c] = "cpu_usage"
        elif "ram_usage" in c:
            col_map[c] = "ram_usage"
        elif "storage" in c:
            col_map[c] = "storage_usage"

    df = df.rename(columns=col_map)

    for col in ["epoch", "cpu_temp", "cpu_usage", "ram_usage", "storage_usage"]:
        df[col] = df[col].astype(str).str.replace(",", ".", regex=False).astype(float)

    df["epoch_readable"] = df["epoch"].apply(epoch_to_datetime)
    df["epoch_str"] = df["epoch_readable"].dt.strftime("%d/%m %H:%M:%S")

    # Média móvel REAL (janela 10)
    df["cpu_usage_sma"] = df["cpu_usage"].rolling(100).mean()
    df["ram_usage_sma"] = df["ram_usage"].rolling(100).mean()
    df["cpu_temp_sma"] = df["cpu_temp"].rolling(100).mean()

    # GRÁFICOS 
    st.subheader("CPU Usage × RAM Usage")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["cpu_usage"].values,
        df["ram_usage"].values,
        df["cpu_usage_sma"].fillna(df["cpu_usage"]),
        "CPU (%)",
        "RAM (%)",
        "Média Móvel CPU",
        "CPU × RAM"
    ))

    st.subheader("CPU Temperature × Storage Usage")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["cpu_temp"].values,
        df["storage_usage"].values,
        df["cpu_temp_sma"].fillna(df["cpu_temp"]),
        "Temp CPU (°C)",
        "Armazenamento (%)",
        "Média Móvel Temp",
        "Temperatura × Armazenamento"
    ))

    st.subheader("RAM Usage × CPU Temperature")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["ram_usage"].values,
        df["cpu_temp"].values,
        df["ram_usage_sma"].fillna(df["ram_usage"]),
        "RAM (%)",
        "Temp CPU (°C)",
        "Média Móvel RAM",
        "RAM × Temp CPU"
    ))

    st.subheader("Storage Usage × Epoch")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["storage_usage"].values,
        df["epoch"].values,
        df["storage_usage"].rolling(10).mean().fillna(df["storage_usage"]),
        "Armazenamento (%)",
        "Tempo",
        "Média Móvel Armazenamento",
        "Armazenamento × Tempo"
    ))



# ULTRASSÔNICO

elif pagina == "Ultrassônico":
    st.title(" Sensor Ultrassônico")

    df = pd.read_csv("ultrasonic.csv")
    df.columns = [c.strip().lower().replace(",", "").replace(" ", "_") for c in df.columns]

    df["epoch"] = df["epoch"].astype(float)
    df["distance_mm"] = df["distance_mm"].astype(float)

    df["epoch_readable"] = df["epoch"].apply(epoch_to_datetime)
    df["epoch_str"] = df["epoch_readable"].dt.strftime("%d/%m %H:%M:%S")

    df["dist_sma"] = df["distance_mm"].rolling(100).mean()

    st.subheader("Distância × Média Móvel")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["distance_mm"].values,              
        df["distance_mm"].values,              
        df["dist_sma"].fillna(df["distance_mm"]),  
        "",                                     
        "Distância",
        "Média Móvel",
        "Distância × Média Móvel"
    ))


# CLIMA 

elif pagina == "Clima":
    st.title(" Dados Meteorológicos")

    df = pd.read_csv("weather.csv")
    df.columns = [c.strip().lower().replace(",", "").replace(" ", "_") for c in df.columns]

    df["epoch"] = df["epoch"].astype(float)
    df["epoch_readable"] = df["epoch"].apply(epoch_to_datetime)
    df["epoch_str"] = df["epoch_readable"].dt.strftime("%d/%m %H:%M:%S")

    df["temp_sma"] = df["current_temperature_2m"].rolling(100).mean()
    df["umid_sma"] = df["current_relative_humidity_2m"].rolling(100).mean()

    st.subheader("Temperatura × Umidade")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["current_temperature_2m"].values,
        df["current_relative_humidity_2m"].values,
        df["temp_sma"].fillna(df["current_temperature_2m"]),
        "Temperatura (°C)",
        "Umidade (%)",
        "Média Móvel Temp",
        "Temperatura × Umidade"
    ))

    st.subheader("Umidade × Chuva Real")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["current_relative_humidity_2m"].values,
        df["current_rain"].values,
        df["umid_sma"].fillna(df["current_relative_humidity_2m"]),
        "Umidade (%)",
        "Chuva (mm/h)",
        "Média Móvel Umidade",
        "Umidade × Chuva"
    ))

    st.subheader("Precipitação × Chuva contínua")
    st.pyplot(plot_line(
        df["epoch_str"].tolist(),
        df["current_precipitation"].values,
        df["current_rain"].values,
        df["current_precipitation"].rolling(10).mean().fillna(df["current_precipitation"]),
        "Precipitação (mm/h)",
        "Chuva contínua (mm/h)",
        "Média Móvel Precipitação",
        "Precipitação × Chuva contínua"
    ))