import streamlit as st
import pandas as pd
import os
import folium
from streamlit_folium import st_folium

# =========================
# ⚙️ SESSION STATE
# =========================
if "favorit" not in st.session_state:
    st.session_state.favorit = []

# =========================
# ⚙️ CONFIG
# =========================
st.set_page_config(page_title="Katalog Anggrek", layout="wide")

# =========================
# 🎨 BACKGROUND + STYLE
# =========================
st.markdown("""
<style>
.stApp {
    background-color: #f0f8ff;
}
button[kind="secondary"]:hover {
    transform: scale(1.05);
    transition: 0.3s;
}
</style>
""", unsafe_allow_html=True)

# =========================
# 🖼️ BANNER
# =========================
if os.path.exists("anggrekku.jpg"):
    st.image("anggrekku.jpg", use_container_width=True)

st.title("Welcomee")
st.divider()

# =========================
# 📂 LOAD DATA
# =========================
if not os.path.exists("data_anggrek1.csv"):
    st.error("File CSV tidak ditemukan!")
    st.stop()

df = pd.read_csv("data_anggrek1.csv")
df = df.dropna(subset=["foto"])

# =========================
# 🔀 TABS
# =========================
tab1, tab2, tab3 = st.tabs(["🌸 Katalog", "❤️ Favorit", "🛒 Checkout"])

# =========================
# 🌸 TAB 1: KATALOG
# =========================
with tab1:
    st.subheader("🔎 Cari & Filter")

    col1, col2 = st.columns(2)

    with col1:
        kategori_list = ["Semua"] + sorted(df['kategori'].dropna().unique().tolist())
        selected_kategori = st.selectbox("Pilih Kategori", kategori_list)

    with col2:
        search_nama = st.text_input("Cari Nama")

    df_filtered = df.copy()

    if selected_kategori != "Semua":
        df_filtered = df_filtered[df_filtered['kategori'] == selected_kategori]

    if search_nama:
        df_filtered = df_filtered[
            df_filtered['nama'].str.contains(search_nama, case=False, na=False)
        ]

    st.success(f"Menampilkan {len(df_filtered)} anggrek")

    if df_filtered.empty:
        st.warning("Tidak ada data")
    else:
        for kat in df_filtered['kategori'].unique():
            st.header(f"🌿 {kat.capitalize()}")
            data_kat = df_filtered[df_filtered['kategori'] == kat]

            cols = st.columns(4)

            for i, row in data_kat.reset_index().iterrows():
                nama_foto = str(row['foto']).strip()
                item_id = f"{row['nama']}_{row['foto']}"

                with cols[i % 4]:
                    if os.path.exists(nama_foto):
                        st.image(nama_foto, use_container_width=True)
                        st.subheader(row['nama'])

                        is_fav = item_id in st.session_state.favorit

                        if st.button(
                            "❤️ Hapus" if is_fav else "🤍 Favorit",
                            key=item_id
                        ):
                            if is_fav:
                                st.session_state.favorit.remove(item_id)
                            else:
                                st.session_state.favorit.append(item_id)
                            st.rerun()

                        st.markdown(f"### Rp {row['harga']:,.0f}".replace(",", "."))
                        st.markdown(f"**Status:** {row['status']}")
                    else:
                        st.warning("Foto tidak ditemukan")

            st.divider()

# =========================
# ❤️ TAB 2: FAVORIT
# =========================
with tab2:
    st.subheader("❤️ Favorit Saya")

    if st.session_state.favorit:
        df_fav = df[df.apply(
            lambda row: f"{row['nama']}_{row['foto']}" in st.session_state.favorit,
            axis=1
        )]

        cols = st.columns(4)

        for i, row in df_fav.reset_index().iterrows():
            with cols[i % 4]:
                st.image(row['foto'], use_container_width=True)
                st.subheader(row['nama'])
                st.markdown(f"### Rp {row['harga']:,.0f}".replace(",", "."))
                st.markdown(f"Status: {row['status']}")

                item_id = f"{row['nama']}_{row['foto']}"

                if st.button("❌ Hapus", key=f"hapus_{item_id}"):
                    st.session_state.favorit.remove(item_id)
                    st.rerun()
    else:
        st.info("Belum ada favorit")

# =========================
# 🛒 TAB 3: CHECKOUT
# =========================
with tab3:
    st.subheader("🛒 Checkout")

    df_checkout = pd.DataFrame()

    if st.session_state.favorit:
        df_checkout = df[df.apply(
            lambda row: f"{row['nama']}_{row['foto']}" in st.session_state.favorit,
            axis=1
        )]

        total = df_checkout['harga'].sum()

        for _, row in df_checkout.iterrows():
            st.write(f"• {row['nama']} - Rp {row['harga']:,.0f}".replace(",", "."))

        st.markdown(f"## 💰 Total: Rp {total:,.0f}".replace(",", "."))
    else:
        st.info("Keranjang kosong")

    # FORM
    st.subheader("🧾 Data Pembeli")

    col1, col2 = st.columns(2)

    with col1:
        nama = st.text_input("Nama")

    with col2:
        hp = st.text_input("No HP")

    alamat = st.text_area("Alamat")
    catatan = st.text_area("Catatan")

    if st.button("📲 Checkout"):
        if df_checkout.empty:
            st.warning("Keranjang kosong")
        elif not nama or not hp or not alamat:
            st.warning("Lengkapi data")
        else:
            no_toko = "6289624566234"

            pesan = "Halo, saya ingin memesan:%0A"

            for _, row in df_checkout.iterrows():
                pesan += f"- {row['nama']} (Rp {row['harga']:,.0f})%0A"

            pesan += f"%0ATotal: Rp {total:,.0f}"
            pesan += f"%0A%0ANama: {nama}"
            pesan += f"%0ANo HP: {hp}"
            pesan += f"%0AAlamat: {alamat}"

            if catatan:
                pesan += f"%0ACatatan: {catatan}"

            link = f"https://wa.me/{no_toko}?text={pesan}"

            st.success("Siap kirim pesanan!")
            st.link_button("🚀 Kirim ke WhatsApp", link)

# =========================
# 📍 FOOTER + MAP
# =========================
st.divider()
st.subheader("📍 Lokasi Toko")

col1, col2 = st.columns([2, 1])

with col1:
    lat, lon = -7.776545388966063,110.37397508062615

    m = folium.Map(location=[lat, lon], zoom_start=15)

    folium.Marker(
        [lat, lon],
        tooltip="Toko Anggrek",
        popup="🌸 Toko Anggrek Yogyakarta"
    ).add_to(m)

    st_folium(m, width="100%", height=400)

with col2:
    st.markdown("""
    **🏪 Alamat Galeri:**  
    Jl. C. Simanjuntak No.60  
    Terban, Gondokusuman  
    Yogyakarta  
    """)

    st.link_button(
        "📍 Buka di Google Maps",
        "https://www.google.com/maps?q=-7.776545388966063,110.37397508062615"
    )

    st.link_button(
        "📱 Chat WhatsApp",
        "https://wa.me/6289624566234"
    )

st.caption("© 2026 Toko Anggrek Digital")