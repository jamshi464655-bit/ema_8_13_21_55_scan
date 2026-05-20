import streamlit as st
import pandas as pd
import yfinance as yf

# Page Configuration - പ്രീമിയം ലുക്ക് നൽകാൻ ഫുൾ വൈഡ് ലേഔട്ട്
st.set_page_config(page_title="EMA Squeeze & Breakout - Nifty F&O", layout="wide")

# Dark Mode & Premium UI Styling (Custom CSS)
st.markdown("""
<style>
    /* മെയിൻ ബാക്ക്ഗ്രൗണ്ട് കടും നീലയും കറുപ്പും ആക്കുന്നു */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    /* ടോപ്പ് ഹെഡർ ബാനർ സ്റ്റൈലിങ് */
    .header-box {
        background: linear-gradient(135deg, #1e1b4b, #2e1042, #0f172a); 
        padding: 30px; 
        border-radius: 20px; 
        color: white; 
        text-align: center; 
        margin-bottom: 30px; 
        border: 1px solid #4f46e5;
        box-shadow: 0 10px 30px rgba(79, 70, 229, 0.2);
    }
    .header-box h1 {
        font-size: 32px;
        font-weight: 800;
        letter-spacing: 1px;
        margin-bottom: 5px;
        background: linear-gradient(to right, #6366f1, #f59e0b, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    /* ഇൻഫോ/മെട്രിക് കാർഡുകൾ */
    .metric-card {
        background: #111827;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #1f2937;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# 📋 NIFTY F&O റോ സ്റ്റോക്ക് ലിസ്റ്റ്
raw_input = """
360ONE, ABB, ABCAPITAL, ADANIENSOL, ADANIENT, ADANIGREEN, ADANIPORTS, ADANIPOWER, ALKEM, AMBER, 
AMBUJACEM, ANGELONE, APOLLOHOSP, ASHOKLEY, ASIANPAINT, ASTRAL, ATGL, AUBANK, AUROPHARMA, AXISBANK, 
BAJAJ-AUTO, BAJFINANCE, BAJAJFINSV, BAJAJHLDNG, BANDHANBNK, BANKBARODA, BANKINDIA, BDL, BEL, BHARATFORG, 
BHEL, BHARTIARTL, BIOCON, BLUESTARCO, BOSCHLTD, BPCL, BRITANNIA, BSE, CANBK, CDSL, 
CGPOWER, CHOLAFIN, CIPLA, COALINDIA, COCHINSHIP, COFORGE, COLPAL, CONCOR, COROMANDEL, CUMMINSIND, 
DABUR, DALBHARAT, DATAPATTERNS, DEEPAKNTR, DELHIVERY, DIVISLAB, DIXON, DLF, DMART, DRREDDY, 
EICHERMOT, ESCORTS, EXIDEIND, FEDERALBNK, FORTIS, GAIL, GLENMARK, GODREJCP, GODREJPROP, GRANULES, 
GRASIM, HAL, HAVELLS, HCLTECH, HDFCAMC, HDFCBANK, HDFCLIFE, HEROMOTOCO, HINDALCO, HINDCOPPER, 
HINDPETRO, HINDUNILVR, HINDZINC, HUDCO, ICICIBANK, ICICIGI, ICICIPRULI, IDFCFIRSTB, IEX, INDGO, 
INDIANB, INDHOTEL, INDUSINDBK, INDUSTOWER, INFY, INOXWIND, IPCALAB, IRB, IRCTC, IREDA, 
IRFC, ITC, JINDALSTEL, JIOFIN, JKCEMENT, JSWENERGY, JSWINFRA, JSWSTEEL, JUBLFOOD, KALYANKJIL, 
KAYNES, KEI, KFINTECH, KOTAKBANK, KPITTECH, LICHSGFIN, LICI, LTIM, 
LTTS, LUPIN, M&M, M&MFIN, MANAPPURAM, MANKIND, MARICO, MARUTI, MAXHEALTH, MAZDOCK, 
MCX, METROPOLIS, MOTHERSON, MOTILALOFS, MPHASIS, MRF, MUTHOOTFIN, NATIONALUM, NAUKRI, NAVINFLUOR, 
NESTLEIND, NHPC, NLCINDIA, NMDC, NTPC, NYKAA, OBEROIRLTY, OFSS, OIL, ONGC, 
PAGEIND, PATANJALI, PAYTM, PBFINTECH, PEL, PERSISTENT, PETRONET, PFC, PHOENIXLTD, PIDILITIND, 
PIIND, PNB, POLYCAB, POWERGRID, PRESTIGE, RADICO, RAILTEL, RAMCOCEM, RBLBANK, RECLTD, 
RELIANCE, RITES, RVNL, SAIL, SBICARD, SBILIFE, SBIN, SHREECEM, SHRIRAMFIN, SIEMENS, 
SJVN, SOLARINDS, SONACOMS, SUNPHARMA, SUNTV, SUPREMEIND, SUZLON, TATACOMM, TATACONSUM, TATAELXSI, 
TATAINVEST, TATAMOTORS, TATAPOWER, TATASTEEL, TATATECH, TCS, TECHM, TITAN, TORNTPHARM, TORNTPOWER, 
TRENT, TRIDENT, TIINDIA, UBL, ULTRACEMCO, UNIONBANK, UNITDSPR, UNOMINDA, UPL, VBL, 
VEDL, VOLTAS, WIPRO, YESBANK, ZOMATO, ZYDUSLIFE
"""

def clean_symbols(text):
    symbols = text.replace('\n', ',').split(',')
    cleaned = sorted(list(set([s.strip() for s in symbols if s.strip()])))
    fixed_list = []
    for s in cleaned:
        if s == "L&T":
            fixed_list.append("LT.NS")
        elif s == "INDGO":
            fixed_list.append("INDIGO.NS")
        else:
            fixed_list.append(s + ".NS")
    return fixed_list

stocks = clean_symbols(raw_input)

def analyze_ema_batch(df_all, symbol):
    try:
        # സിംഗിൾ ഇൻഡെക്സ് അല്ലെങ്കിൽ മൾട്ടി ഇൻഡെക്സ് കോളം സുരക്ഷിതമായി കൈകാര്യം ചെയ്യുന്നു
        if isinstance(df_all.columns, pd.MultiIndex):
            if symbol not in df_all.columns.levels[0]:
                return None
            df = df_all[symbol].dropna()
        else:
            df = df_all.dropna()

        if len(df) < 55: 
            return None

        close_series = df['Close'].squeeze()
        
        # EMA കണക്കാക്കുന്നു (8, 13, 21, 55)
        e8 = close_series.ewm(span=8, adjust=False).mean().iloc[-1]
        e13 = close_series.ewm(span=13, adjust=False).mean().iloc[-1]
        e21 = close_series.ewm(span=21, adjust=False).mean().iloc[-1]
        e55 = close_series.ewm(span=55, adjust=False).mean().iloc[-1]
        
        close = float(close_series.iloc[-1])
        name = symbol.replace(".NS", "")
        
        # TradingView ലൈവ് ചാർട്ട് ലിങ്ക്
        tv_link = f"https://in.tradingview.com/chart/?symbol=NSE:{name}"
        
        max_ema = max(e8, e13, e21, e55)
        min_ema = min(e8, e13, e21, e55)
        
        is_squeezed = (max_ema - min_ema) / close < 0.003  # ഒരല്പം ഫ്ലെക്സിബിൾ ആക്കി
        near_ema = (close > max_ema) and ((close - max_ema) / close < 0.0015)
        
        if close > e55 and (is_squeezed or near_ema):
            status = "🔥 SQUEEZE" if is_squeezed else "🚀 NEAR BREAKOUT"
            return {
                "Stock": name,
                "Price (₹)": round(close, 2),
                "EMA 55": round(e55, 2),
                "Status": status,
                "TradingView Chart": tv_link
            }
    except:
        return None
    return None

# Top Dashboard Header Banner
st.markdown("""
<div class="header-box">
    <h1>⚡ EASYCHARTS PRO — INTRADAY EMA TERMINAL</h1>
    <p style="color: #94a3b8; font-size: 16px;">5-Minute ടൈംഫ്രെയിമിൽ Nifty F&O സ്റ്റോക്കുകളിലെ ബ്രേക്ക്ഔട്ടുകൾ കണ്ടെത്തുന്നു</p>
</div>
""", unsafe_allow_html=True)

if st.button('🔍 ഇൻട്രാഡേ F&O സ്കാനിംഗ് തുടങ്ങുക', use_container_width=True):
    try:
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("⚡ Downloading 5-Min F&O Data in Ultra-Speed Batch...")
        
        # 💡 ഇന്റർവെൽ 5m ആയതിനാൽ സുരക്ഷിതമായി 5 ദിവസത്തെ ഡാറ്റ എടുക്കുന്നു (3d ചിലപ്പോൾ പോരാതെ വരാം)
        all_data = yf.download(stocks, period="5d", interval="5m", group_by="ticker", progress=False)
        
        total_stocks = len(stocks)
        for i, s in enumerate(stocks):
            if i % 10 == 0:
                status_text.text(f"Scanning F&O Trends: {i}/{total_stocks} Stocks Done")
                progress_bar.progress((i + 1) / total_stocks)
                
            res = analyze_ema_batch(all_data, s)
            if res:
                results.append(res)
                
        progress_bar.progress(1.0)
        status_text.text("✅ Nifty F&O സ്കാനിംഗ് പൂർത്തിയായി!")
        
        if results:
            final_df = pd.DataFrame(results)
            
            # മുകളിൽ കാണിക്കുന്ന ഇൻഫോ മെട്രിക്സ് കാർഡുകൾ
            squeezed_count = len(final_df[final_df["Status"] == "🔥 SQUEEZE"])
            breakout_count = len(final_df[final_df["Status"] == "🚀 NEAR BREAKOUT"])
            
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f'<div class="metric-card"><h4 style="color: #f59e0b; margin:0;">🔥 SQUEEZE ZONE</h4><h2 style="margin:5px 0 0 0;">{squeezed_count} Stocks</h2></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="metric-card"><h4 style="color: #10b981; margin:0;">🚀 NEAR BREAKOUT</h4><h2 style="margin:5px 0 0 0;">{breakout_count} Stocks</h2></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="metric-card"><h4 style="color: #6366f1; margin:0;">🎯 TOTAL FOUND</h4><h2 style="margin:5px 0 0 0;">{len(final_df)} Stocks</h2></div>', unsafe_allow_html=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("### 📈 Live Scan Terminal Output")
            
            # Streamlit ടേബിളിൽ ലിങ്ക് ക്ലിക്ക് ചെയ്യാവുന്ന രീതിയിലാക്കാൻ (Link Column Configuration)
            st.data_editor(
                final_df,
                column_config={
                    "TradingView Chart": st.column_config.LinkColumn(
                        "TradingView 🔗",
                        help="ക്ലിക്ക് ചെയ്താൽ ലൈവ് ചാർട്ട് കാണാം",
                        display_text="Open Chart 📈"
                    ),
                    "Price (₹)": st.column_config.NumberColumn(format="₹ %.2f"),
                    "EMA 55": st.column_config.NumberColumn(format="₹ %.2f")
                },
                use_container_width=True,
                hide_index=True,
                disabled=True
            )
        else:
            st.info("നിലവിൽ ബ്രേക്ക്ഔട്ട് സോണിൽ F&O സ്റ്റോക്കുകൾ ഒന്നും തന്നെയില്ല.")
            
    except Exception as e:
        st.error(f"Error: {e}")
else:
    st.markdown("""
    <div style="text-align: center; padding: 40px; background: #111827; border-radius: 12px; border: 1px dashed #374151;">
        <p style="color: #9ca3af; font-size: 16px; margin: 0;">സിസ്റ്റം റെഡിയാണ്. <b>🔍 ഇൻട്രാഡേ F&O സ്കാനിംഗ് തുടങ്ങുക</b> ബട്ടൺ അമർത്തുക.</p>
    </div>
    """, unsafe_allow_html=True)
