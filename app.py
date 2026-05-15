import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Konfigurasi halaman
st.set_page_config(
    page_title="StockSense Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"  # Sidebar tertutup di HP
)

# Custom CSS Dark Theme + Responsive
st.markdown("""
<style>
    /* Background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1a1a2e;
    }
    
    /* Metric */
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: bold;
        color: #00ff88;
    }
    
    /* Tombol */
    .stButton>button {
        background: linear-gradient(90deg, #00ff88, #00b4d8);
        color: #000;
        font-weight: bold;
        border-radius: 10px;
        padding: 15px 20px;
        border: none;
        width: 100%;
        font-size: 16px;
        touch-action: manipulation;  /* Biar responsif di HP */
    }
    
    .stButton>button:hover {
        transform: scale(1.02);
        transition: 0.3s;
    }
    
    /* Teks */
    h1, h2, h3 { color: #ffffff; }
    p { color: #cccccc; }
    
    /* Input text lebih besar (biar gampang diketik di HP) */
    input[type="text"] {
        font-size: 16px !important;
        padding: 12px !important;
    }
    
    /* Select box lebih besar */
    .stSelectbox select {
        font-size: 16px !important;
        padding: 12px !important;
    }
    
    /* ============================================ */
    /* RESPONSIVE - TAMPILAN ANDROID/HP */
    /* ============================================ */
    
    @media screen and (max-width: 768px) {
        h1 {
            font-size: 28px !important;
        }
        
        h2 {
            font-size: 20px !important;
        }
        
        div[data-testid="column"] {
            width: 50% !important;
            flex: 0 0 50% !important;
        }
        
        section[data-testid="stSidebar"] {
            width: 100% !important;
        }
        
        .stButton>button {
            padding: 18px !important;
            font-size: 18px !important;
        }
        
        .stApp {
            padding: 10px !important;
        }
        
        .js-plotly-plot {
            height: 400px !important;
        }
    }
    
    @media screen and (max-width: 480px) {
        h1 {
            font-size: 22px !important;
        }
        
        h2 {
            font-size: 18px !important;
        }
        
        div[data-testid="column"] {
            width: 100% !important;
            flex: 0 0 100% !important;
        }
        
        div[data-testid="stMetricValue"] {
            font-size: 20px !important;
        }
        
        .js-plotly-plot {
            height: 300px !important;
        }
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div style="text-align: center; padding: 20px;">
    <h1 style="font-size: 45px; margin: 0;">📈 StockSense Analytics</h1>
    <p style="font-size: 18px; color: #888;">Platform Analisis Teknikal Saham Real-Time</p>
    <hr style="width: 50%; border: 1px solid #00ff88;">
</div>
""", unsafe_allow_html=True)

# Sidebar input
with st.sidebar:
    st.markdown("### ⚙️ Parameter Analisis")
    ticker = st.text_input("Kode Saham", value="BBCA.JK", placeholder="Contoh: BBCA.JK, TLKM.JK, AAPL")
    period = st.selectbox("Periode Data", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
    interval = st.selectbox("Interval", ["1d", "1wk", "1mo"], index=0)
    ma_short = st.slider("MA Cepat (hari)", 5, 100, 20)
    ma_long = st.slider("MA Lambat (hari)", 10, 200, 50)
    analisa = st.button("🔍 Analisis Saham", use_container_width=True)
    st.markdown("---")
    st.caption("© 2025 Tugas Akhir Informatika")

# Main Content
if analisa:
    if not ticker:
        st.error("Masukkan kode saham terlebih dahulu!")
    else:
        try:
            with st.spinner("Mengambil data..."):
                saham = yf.Ticker(ticker)
                df = saham.history(period=period, interval=interval)
                info = saham.info

            if df.empty:
                st.error("Data tidak ditemukan. Cek kembali kode saham.")
            else:
                # Informasi fundamental
                nama = info.get('longName', ticker)
                st.markdown(f"## 📊 {nama} ({ticker})")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    harga = df['Close'].iloc[-1]
                    format_harga = f"Rp {harga:,.0f}" if ".JK" in ticker else f"$ {harga:.2f}"
                    st.metric("💰 Harga", format_harga)
                with col2:
                    st.metric("📦 Volume", f"{df['Volume'].iloc[-1]:,}")
                with col3:
                    change = ((df['Close'].iloc[-1] - df['Close'].iloc[-2]) / df['Close'].iloc[-2]) * 100 if len(df) > 1 else 0
                    st.metric("📈 Perubahan", f"{change:.2f}%")
                with col4:
                    st.metric("🏢 Market Cap", f"{info.get('marketCap', 'N/A'):,}")

                # Perhitungan indikator teknikal
                df['SMA_short'] = df['Close'].rolling(window=ma_short).mean()
                df['SMA_long'] = df['Close'].rolling(window=ma_long).mean()
                
                # RSI
                delta = df['Close'].diff()
                gain = delta.where(delta > 0, 0)
                loss = -delta.where(delta < 0, 0)
                avg_gain = gain.rolling(window=14).mean()
                avg_loss = loss.rolling(window=14).mean()
                rs = avg_gain / avg_loss
                df['RSI'] = 100 - (100 / (1 + rs))
                
                # MACD
                ema12 = df['Close'].ewm(span=12, adjust=False).mean()
                ema26 = df['Close'].ewm(span=26, adjust=False).mean()
                df['MACD'] = ema12 - ema26
                df['Signal_line'] = df['MACD'].ewm(span=9, adjust=False).mean()
                df['MACD_hist'] = df['MACD'] - df['Signal_line']
                
                # Sinyal
                def generate_signal(row):
                    if pd.isna(row['SMA_short']) or pd.isna(row['SMA_long']):
                        return 'Netral'
                    if row['SMA_short'] > row['SMA_long'] and row['RSI'] < 70:
                        return 'Beli'
                    elif row['SMA_short'] < row['SMA_long'] and row['RSI'] > 30:
                        return 'Jual'
                    else:
                        return 'Netral'
                
                df['Signal_trading'] = df.apply(generate_signal, axis=1)

                # Grafik
                st.markdown("### 📉 Analisis Teknikal")
                fig = make_subplots(
                    rows=4, cols=1, shared_xaxes=True,
                    vertical_spacing=0.03,
                    row_heights=[0.5, 0.15, 0.15, 0.2],
                    subplot_titles=("Harga & Moving Average", "Volume", "RSI", "MACD")
                )
                
                # Candlestick
                fig.add_trace(go.Candlestick(x=df.index, open=df['Open'], high=df['High'],
                                             low=df['Low'], close=df['Close'], name='Harga'), row=1, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=df['SMA_short'], line=dict(color='#00ff88', width=2), name=f'SMA {ma_short}'), row=1, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=df['SMA_long'], line=dict(color='#ff4444', width=2), name=f'SMA {ma_long}'), row=1, col=1)
                
                # Volume
                colors = ['#00ff88' if c >= o else '#ff4444' for c, o in zip(df['Close'], df['Open'])]
                fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name='Volume', marker_color=colors), row=2, col=1)
                
                # RSI
                fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], line=dict(color='#9b59b6', width=2), name='RSI'), row=3, col=1)
                fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=3, col=1)
                fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=3, col=1)
                
                # MACD
                fig.add_trace(go.Scatter(x=df.index, y=df['MACD'], line=dict(color='#00b4d8', width=2), name='MACD'), row=4, col=1)
                fig.add_trace(go.Scatter(x=df.index, y=df['Signal_line'], line=dict(color='#ff6b6b', width=2), name='Signal'), row=4, col=1)
                macd_colors = ['#00ff88' if val >= 0 else '#ff4444' for val in df['MACD_hist']]
                fig.add_trace(go.Bar(x=df.index, y=df['MACD_hist'], name='Histogram', marker_color=macd_colors), row=4, col=1)
                
                # Layout grafik
                fig.update_layout(
                    template="plotly_dark",
                    height=800,
                    showlegend=False,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    xaxis_rangeslider_visible=False,
                    dragmode="pan"  # Bisa di-drag di HP
                )
                fig.update_xaxes(gridcolor='rgba(255,255,255,0.1)')
                fig.update_yaxes(gridcolor='rgba(255,255,255,0.1)')
                
                st.plotly_chart(fig, use_container_width=True)

                # Sinyal
                st.markdown("### 🎯 Sinyal Trading")
                recent = df[['Close', 'SMA_short', 'SMA_long', 'RSI', 'Signal_trading']].dropna().tail(10)
                last_signal = recent['Signal_trading'].iloc[-1] if not recent.empty else 'Netral'
                
                if last_signal == 'Beli':
                    st.markdown("""
                    <div style="background: linear-gradient(90deg, #00ff88, #00b4d8); padding: 25px; border-radius: 15px; text-align: center;">
                        <h2 style="color: #000; margin: 0;">✅ SINYAL BELI</h2>
                        <p style="color: #000; font-size: 14px;">Golden Cross terdeteksi & RSI tidak overbought</p>
                    </div>
                    """, unsafe_allow_html=True)
                elif last_signal == 'Jual':
                    st.markdown("""
                    <div style="background: linear-gradient(90deg, #ff4444, #ff6b6b); padding: 25px; border-radius: 15px; text-align: center;">
                        <h2 style="color: #fff; margin: 0;">❌ SINYAL JUAL</h2>
                        <p style="color: #fff; font-size: 14px;">Death Cross terdeteksi & RSI tidak oversold</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style="background: rgba(255,255,255,0.1); padding: 25px; border-radius: 15px; text-align: center; border: 1px solid #555;">
                        <h2 style="color: #fff; margin: 0;">⚪ SINYAL NETRAL</h2>
                        <p style="color: #aaa; font-size: 14px;">Tidak ada sinyal kuat, tunggu konfirmasi</p>
                    </div>
                    """, unsafe_allow_html=True)

                # Tabel data
                st.markdown("### 📋 Data Terbaru")
                recent_display = recent.copy()
                recent_display['Close'] = recent_display['Close'].apply(lambda x: f"Rp {x:,.0f}" if ".JK" in ticker else f"$ {x:.2f}")
                st.dataframe(recent_display, use_container_width=True)

                # Data mentah
                with st.expander("📁 Lihat Data Mentah"):
                    st.dataframe(df, use_container_width=True)

        except Exception as e:
            st.error(f"Terjadi kesalahan: {e}")

else:
    # Tampilan awal
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 50px 20px; background: rgba(255,255,255,0.05); border-radius: 20px;">
            <p style="font-size: 80px; margin: 0;">📈</p>
            <h2 style="margin: 20px 0;">Siap Menganalisis Saham</h2>
            <p style="color: #888;">Masukkan kode saham di sidebar dan klik tombol analisis</p>
            <p style="color: #555; font-size: 14px;">Contoh: BBCA.JK • TLKM.JK • ASII.JK • AAPL • TSLA</p>
        </div>
        """, unsafe_allow_html=True)