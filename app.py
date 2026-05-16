import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="EMA Squeeze & Breakout - Nifty F&O", layout="wide")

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
        if symbol not in df_all.columns.levels[0]:
            return None
            
        df = df_all[symbol].dropna()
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
        
        # TradingView ചാറ്റ് ലിങ്ക് നിർമ്മിക്കുന്നു (NSE:RELIANCE ഫോർമാറ്റിൽ)
        tv_link = f"https://in.tradingview.com/chart/?symbol=NSE:{name}"
        
        max_ema = max(e8, e13, e21, e55)
        min_ema = min(e8, e13, e21, e55)
        
        is_squeezed = (max_ema - min_ema) / close < 0.002
        near_ema = (close > max_ema) and ((close - max_ema) / close < 0.001)
        
        if close > e55 and (is_squeezed or near_ema):
            status = "🔥 SQUEEZE / CONSOLIDATION" if is_squeezed else "🚀 NEAR BREAKOUT"
            return {
                "Stock": name,
                "Price": round(close, 2),
                "EMA 55": round(e55, 2),
                "Status": status,
                "Chart": tv_link  # ലിങ്ക് ഇവിടെ ചേർക്കുന്നു
            }
    except:
        return None
    return None

# Streamlit UI Design
st.markdown("<h1 style='text-align: center; color: #FF9800;'>Intraday EMA Breakout Scanner ⚡ (F&O)</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>5-Minute ടൈംഫ്രെയിമിൽ Nifty F&O സ്റ്റോക്കുകളിലെ ബ്രേക്ക്ഔട്ടുകൾ കണ്ടെത്തുന്നു.</p>", unsafe_allow_html=True)

if st.button('🔍 ഇൻട്രാഡേ F&O സ്കാനിംഗ് തുടങ്ങുക'):
    try:
        results = []
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("⚡ Downloading 5-Min F&O Data in Ultra-Speed Batch...")
        
        all_data = yf.download(stocks, period="3d", interval="5m", group_by="ticker", progress=False)
        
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
            st.subheader(f"🎯 ബ്രേക്ക്ഔട്ട് സാധ്യതയുള്ള എഫ്&ഓ സ്റ്റോക്കുകൾ ({len(final_df)})")
            
            # 💡 Streamlit ടേബിളിൽ ലിങ്ക് ക്ലിക്ക് ചെയ്യാവുന്ന രീതിയിലാക്കാൻ (Link Column Configuration)
            st.data_editor(
                final_df,
                column_config={
                    "Chart": st.column_config.LinkColumn(
                        "TradingView 🔗",
                        help="ക്ലിക്ക് ചെയ്താൽ ലൈവ് ചാറ്റ് കാണാം",
                        display_text="Click here"
                    )
                },
                use_container_width=True,
                hide_index=True,
                disabled=True # ടേബിൾ എഡിറ്റ് ചെയ്യാതിരിക്കാൻ
            )
        else:
            st.info("നിലവിൽ ബ്രേക്ക്ഔട്ട് സോണിൽ F&O സ്റ്റോക്കുകൾ ഒന്നും തന്നെയില്ല.")
            
    except Exception as e:
        st.error(f"Error: {e}")
