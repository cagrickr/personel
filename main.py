import streamlit as st
import sqlite3
import pandas as pd

# ------------------------
# DATABASE
# ------------------------
def create_table():
    conn = sqlite3.connect("personel.db")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS personel(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ad TEXT,
        soyad TEXT,
        departman TEXT,
        maas INTEGER
    )""")
    conn.commit()
    conn.close()

def add_personel(ad, soyad, departman, maas):
    conn = sqlite3.connect("personel.db")
    c = conn.cursor()
    c.execute("INSERT INTO personel(ad, soyad, departman, maas) VALUES (?,?,?,?)",
              (ad, soyad, departman, maas))
    conn.commit()
    conn.close()

def get_personeller():
    conn = sqlite3.connect("personel.db")
    c = conn.cursor()
    c.execute("SELECT * FROM personel")
    data = c.fetchall()
    conn.close()
    return data

def update_personel(id, ad, soyad, departman, maas):
    conn = sqlite3.connect("personel.db")
    c = conn.cursor()
    c.execute("UPDATE personel SET ad=?, soyad=?, departman=?, maas=? WHERE id=?",
              (ad, soyad, departman, maas, id))
    conn.commit()
    conn.close()

def delete_personel(id):
    conn = sqlite3.connect("personel.db")
    c = conn.cursor()
    c.execute("DELETE FROM personel WHERE id=?", (id,))
    conn.commit()
    conn.close()

def clear_personeller():
    conn = sqlite3.connect("personel.db")
    c = conn.cursor()
    c.execute("DELETE FROM personel")
    conn.commit()
    conn.close()

# ------------------------
# STREAMLIT ARAYÜZ
# ------------------------
create_table()
st.title("👤 Personel Veritabanı Uygulaması")

menu = ["Personel Ekle", "Personel Listesi"]
secim = st.sidebar.selectbox("Menü", menu)

# --- Personel Ekle ---
if secim == "Personel Ekle":
    st.subheader("Yeni Personel Ekle")

    ad = st.text_input("Ad")
    soyad = st.text_input("Soyad")

    departman = st.selectbox("Departman", [
        "Muhasebe",
        "İK",
        "IT",
        "Üretim",
        "Kalite",
        "Satış",
        "Bakım Onarım",
        "Depo"
    ])

    maas_input = st.text_input("Maaş (örn: 20.000)", value="")

    # Maaşı sayıya çevir ve formatla
    if maas_input:
        try:
            raw_number = int(maas_input.replace(".", "").replace(",", ""))
            formatted = f"{raw_number:,}".replace(",", ".")
            st.text_input("Biçimlenmiş Maaş", formatted, disabled=True)
        except:
            st.warning("Lütfen sadece sayı giriniz.")

    if st.button("Kaydet"):
        try:
            raw_number = int(maas_input.replace(".", "").replace(",", ""))
            add_personel(ad, soyad, departman, raw_number)
            st.success("Personel başarıyla eklendi!")
            st.experimental_rerun()
        except:
            st.error("Maaş formatı hatalı!")

# --- Personel Listesi ---
elif secim == "Personel Listesi":
    st.subheader("Tüm Personeller")
    data = get_personeller()

    if data:
        df = pd.DataFrame(data, columns=["ID", "Ad", "Soyad", "Departman", "Maaş"])
        df["Maaş"] = df["Maaş"].apply(lambda x: f"{x:,}".replace(",", ".") + " TL")

        silinecek_ids = []
        for i, row in df.iterrows():
            with st.container():
                cols = st.columns([0.05, 0.6, 0.35])
                with cols[0]:
                    checked = st.checkbox("", key=f"check_{row['ID']}")
                    if checked:
                        silinecek_ids.append(row["ID"])
                with cols[1]:
                    st.write(f"{row['Ad']} {row['Soyad']} - {row['Departman']} - {row['Maaş']}")
                with cols[2]:
                    with st.expander("Düzenle", expanded=False):
                        new_ad = st.text_input("Ad", value=row["Ad"], key=f"edit_ad_{row['ID']}")
                        new_soyad = st.text_input("Soyad", value=row["Soyad"], key=f"edit_soyad_{row['ID']}")
                        new_departman = st.selectbox("Departman", [
                            "Muhasebe",
                            "İK",
                            "IT",
                            "Üretim",
                            "Kalite",
                            "Satış",
                            "Bakım Onarım",
                            "Depo"
                        ], index=["Muhasebe","İK","IT","Üretim","Kalite","Satış","Bakım Onarım","Depo"].index(row["Departman"]), key=f"edit_dep_{row['ID']}")
                        new_maas_input = st.text_input("Maaş", value=str(row["Maaş"]).replace(" TL","").replace(".",""), key=f"edit_maas_{row['ID']}")
                        if st.button("Kaydet", key=f"save_{row['ID']}"):
                            try:
                                new_maas = int(new_maas_input.replace(".", "").replace(",", ""))
                                update_personel(row["ID"], new_ad, new_soyad, new_departman, new_maas)
                                st.success("Personel güncellendi!")
                                st.experimental_rerun()
                            except:
                                st.error("Maaş formatı hatalı!")

        if silinecek_ids:
            if st.button("Seçilenleri Sil"):
                for pid in silinecek_ids:
                    delete_personel(pid)
                st.success("Seçilen personeller silindi!")
                st.experimental_rerun()

        if st.button("Tümünü Temizle"):
            clear_personeller()
            st.success("Tüm personel kayıtları silindi!")
            st.experimental_rerun()

    else:
        st.info("Henüz kayıt yok.")
