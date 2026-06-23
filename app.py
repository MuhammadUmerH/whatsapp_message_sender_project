
import streamlit as st
import pandas as pd
import time, urllib.parse, re

st.set_page_config(page_title="WhatsApp Bulk Sender", page_icon="💬", layout="wide")

if "df" not in st.session_state: st.session_state.df=None
if "statuses" not in st.session_state: st.session_state.statuses=[]
if "paused" not in st.session_state: st.session_state.paused=False
if "log" not in st.session_state: st.session_state.log=[]

def clean_number(raw, cc="92"):
    d=re.sub(r"\D","",str(raw))
    if not d: return ""
    if len(d)>=11: return d
    return cc+d

def wa_link(n,m):
    return f"https://wa.me/{n}?text={urllib.parse.quote(str(m))}"

st.title("💬 WhatsApp Bulk Message Sender")

uploaded=st.file_uploader("Upload CSV/XLSX", type=["csv","xlsx","xls"])
country=st.text_input("Country Code","92")
delay=st.slider("Delay Between Messages (seconds)",1,15,3)

if uploaded:
    df=pd.read_csv(uploaded,dtype=str) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded,dtype=str)
    num=[c for c in df.columns if "num" in c.lower() or "phone" in c.lower()]
    msg=[c for c in df.columns if "msg" in c.lower() or "message" in c.lower()]
    if num and msg:
        df=df[[num[0],msg[0]]]
        df.columns=["Buyer Num","Message"]
        st.session_state.df=df
        st.session_state.statuses=["Pending"]*len(df)

if st.session_state.df is not None:
    df=st.session_state.df.copy()
    df["Status"]=st.session_state.statuses
    st.dataframe(df,use_container_width=True)

    c1,c2,c3=st.columns(3)
    if c1.button("▶ Resume"): st.session_state.paused=False
    if c2.button("⏸ Pause"): st.session_state.paused=True
    if c3.button("🔄 Reset"):
        st.session_state.statuses=["Pending"]*len(st.session_state.df)
        st.session_state.log=[]

    if st.button("Send All via WhatsApp"):
        progress=st.progress(0)
        for i,row in st.session_state.df.iterrows():
            if st.session_state.paused: break
            num=clean_number(row["Buyer Num"],country)
            if not num:
                st.session_state.statuses[i]="Skipped"
                continue
            st.session_state.statuses[i]="Sent"
            st.session_state.log.append(f"Opened {num}")
            st.markdown(f"### Contact {i+1}: [Open WhatsApp]({wa_link(num,row['Message'])})")
            progress.progress((i+1)/len(st.session_state.df))
            time.sleep(delay)

    st.subheader("Activity Log")
    for l in st.session_state.log[-100:]:
        st.write(l)
