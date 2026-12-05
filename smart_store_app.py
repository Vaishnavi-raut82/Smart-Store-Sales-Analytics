import streamlit as st
import pandas as pd
import sqlite3
from datetime import date, datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="NEXUS | Smart Store Analytics",
    page_icon="🛍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_NAME = "smart_store.db"

# ---------------- DATABASE ----------------
def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total REAL NOT NULL,
                customer TEXT,
                payment TEXT,
                sale_date TEXT NOT NULL
            )
        """)
        conn.commit()

def load_products():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM products ORDER BY name", conn)

def load_sales():
    with get_connection() as conn:
        return pd.read_sql_query("SELECT * FROM sales ORDER BY sale_date DESC", conn)

def seed_demo_data():
    products = load_products()
    if products.empty:
        sample = [
            ("P101", "Wireless Headphones", "Electronics", 1499, 24),
            ("P102", "Smart Watch", "Electronics", 2299, 12),
            ("P103", "Cotton T-Shirt", "Fashion", 499, 40),
            ("P104", "Travel Backpack", "Accessories", 899, 8),
            ("P105", "Water Bottle", "Home & Living", 299, 32),
            ("P106", "Desk Lamp", "Home & Living", 799, 5),
            ("P107", "Running Shoes", "Fashion", 1799, 16),
        ]
        with get_connection() as conn:
            conn.executemany(
                "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
                [(p[0], p[1], p[2], p[3], p[4], date.today().isoformat()) for p in sample]
            )
            conn.commit()

    sales = load_sales()
    if sales.empty:
        pmap = {p[0]: (p[1], p[3]) for p in [
            ("P101", "Wireless Headphones", "", 1499, 24),
            ("P102", "Smart Watch", "", 2299, 12),
            ("P103", "Cotton T-Shirt", "", 499, 40),
            ("P104", "Travel Backpack", "", 899, 8),
            ("P105", "Water Bottle", "", 299, 32),
            ("P106", "Desk Lamp", "", 799, 5),
            ("P107", "Running Shoes", "", 1799, 16),
        ]}
        demo = [
            ("P101", 2, "Aarav", "UPI", 0),
            ("P103", 3, "Riya", "Cash", 1),
            ("P102", 1, "Kabir", "Card", 2),
            ("P105", 4, "Anaya", "UPI", 3),
            ("P107", 1, "Ishaan", "UPI", 4),
            ("P101", 1, "Meera", "Card", 5),
            ("P104", 2, "Dev", "Cash", 6),
            ("P103", 2, "Sara", "UPI", 7),
            ("P106", 1, "Arjun", "Card", 8),
            ("P102", 2, "Aditi", "UPI", 9),
            ("P105", 3, "Neel", "Cash", 10),
            ("P107", 1, "Tara", "UPI", 11),
        ]
        with get_connection() as conn:
            for pid, qty, customer, payment, days_ago in demo:
                name, price = pmap[pid]
                sale_day = (date.today() - timedelta(days=days_ago)).isoformat()
                conn.execute(
                    """INSERT INTO sales
                    (product_id, product_name, quantity, unit_price, total, customer, payment, sale_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (pid, name, qty, price, qty * price, customer, payment, sale_day)
                )
            conn.commit()

init_db()
seed_demo_data()
st.sidebar.markdown("### 🎨 Appearance")

theme = st.sidebar.radio(
    "Select Theme",
    ["🌙 Dark Mode", "☀️ Light Mode"],
    horizontal=True
)


# ---------------- THEME COLORS ----------------

if theme == "☀️ Light Mode":
    ink = "#1e293b"
    muted = "#64748b"
    panel = "#ffffff"
    line = "rgba(0,0,0,.12)"
    app_bg = "#f1f5f9"
    sidebar_bg = "#e2e8f0"
    heading = "#172554"
    hero_bg = "linear-gradient(115deg,#e0e7ff,#ccfbf1)"
    hero_text = "#334155"
    metric_bg = "#ffffff"
    metric_label = "#64748b"
    metric_value = "#172554"
    input_bg = "#ffffff"
    input_text = "#1e293b"
    hr_color = "#cbd5e1"

else:
    ink = "#edf2ff"
    muted = "#9aa8c7"
    panel = "#151e35"
    line = "rgba(255,255,255,.09)"
    app_bg = "radial-gradient(circle at 10% 0%, #253a69 0, #111a30 34%, #0b1020 78%)"
    sidebar_bg = "linear-gradient(180deg,#111a30,#0b1020)"
    heading = "#f4f6ff"
    hero_bg = "linear-gradient(115deg,rgba(104,89,230,.30),rgba(27,190,190,.12)),#151e35"
    hero_text = "#bdc9e5"
    metric_bg = "linear-gradient(145deg,#22304f,#141d33)"
    metric_label = "#9eafd2"
    metric_value = "#ffffff"
    input_bg = "#182440"
    input_text = "#ffffff"
    hr_color = "rgba(255,255,255,.12)"


# ---------------- DYNAMIC STYLE ----------------

st.markdown(f"""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {{
    --ink: {ink};
    --muted: {muted};
    --panel: {panel};
    --line: {line};
}}

html, body, [class*="css"] {{
    font-family: 'DM Sans', sans-serif;
}}

.stApp {{
    background: {app_bg};
    color: {ink};
}}

[data-testid="stSidebar"] {{
    background: {sidebar_bg};
    border-right: 1px solid {line};
}}

[data-testid="stSidebar"] * {{
    color: {ink} !important;
}}

h1, h2, h3 {{
    font-family: 'Space Grotesk', sans-serif !important;
    color: {heading} !important;
}}

p, label, span {{
    color: inherit;
}}

.block-container {{
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}}

.hero {{
    padding: 26px 30px;
    border: 1px solid {line};
    border-radius: 22px;
    background: {hero_bg};
    box-shadow: 0 18px 55px rgba(0,0,0,.12);
    margin-bottom: 22px;
}}

.hero small {{
    color: {muted};
    letter-spacing: 2px;
    font-weight: 700;
}}

.hero h1 {{
    font-size: 34px;
    margin: 8px 0 4px;
}}

.hero p {{
    color: {hero_text};
    margin: 0;
}}

.metric {{
    background: {metric_bg};
    border: 1px solid {line};
    border-radius: 18px;
    padding: 18px 20px;
    min-height: 118px;
    box-shadow: 0 10px 28px rgba(0,0,0,.10);
}}

.metric .label {{
    color: {metric_label};
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    font-weight: 700;
}}

.metric .value {{
    color: {metric_value};
    font-size: 27px;
    font-weight: 800;
    margin-top: 9px;
}}

.metric .sub {{
    color: {muted};
    font-size: 12px;
    margin-top: 3px;
}}

.section-card {{
    background: {panel};
    border: 1px solid {line};
    border-radius: 18px;
    padding: 18px;
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid {line};
    border-radius: 12px;
}}

.stButton>button {{
    border: 0;
    border-radius: 10px;
    font-weight: 700;
    background: linear-gradient(90deg,#7567f8,#22b8b5);
    color: white;
}}

.stButton>button:hover {{
    border: 0;
    color: white;
    filter: brightness(1.08);
}}

.stDownloadButton>button {{
    border-radius: 10px;
}}

div[data-baseweb="input"] input,
div[data-baseweb="select"] > div,
textarea {{
    background: {input_bg} !important;
    color: {input_text} !important;
    border-color: {line} !important;
}}

[data-testid="stMetric"] {{
    background: {panel};
    padding: 16px;
    border-radius: 14px;
    border: 1px solid {line};
}}

hr {{
    border-color: {hr_color};
}}

</style>
""", unsafe_allow_html=True)

# ---------------- HELPERS ----------------
def money(value):
    return f"₹{value:,.0f}"

def metric_card(label, value, sub=""):
    st.markdown(
        f'<div class="metric"><div class="label">{label}</div>'
        f'<div class="value">{value}</div><div class="sub">{sub}</div></div>',
        unsafe_allow_html=True
    )

def refresh_data():
    return load_products(), load_sales()

products, sales = refresh_data()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 🛍️ NEXUS STORE")
    st.caption("SMART MANAGEMENT SYSTEM")
    page = st.radio(
        "NAVIGATION",
        ["Overview Dashboard", "Products & Inventory", "Record a Sale", "Sales Analytics", "Sales History"],
        label_visibility="visible"
    )
    st.markdown("---")
    st.markdown("**Store status**")
    st.success("Database connected")
    st.caption("Data is saved locally in smart_store.db")
    st.markdown("---")
    st.caption("Smart Store Analytics ")

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
  <small>SMART STORE MANAGEMENT </small>
  <h1>Store Command Center ✨</h1>
  <p>Track inventory, understand sales performance and make smarter business decisions.</p>
</div>
""", unsafe_allow_html=True)

products, sales = refresh_data()
if not sales.empty:
    sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
if not products.empty:
    products["stock"] = pd.to_numeric(products["stock"], errors="coerce").fillna(0)
    products["price"] = pd.to_numeric(products["price"], errors="coerce").fillna(0)

# ---------------- DASHBOARD ----------------
if page == "Overview Dashboard":
    total_revenue = sales["total"].sum() if not sales.empty else 0
    total_orders = len(sales)
    units_sold = int(sales["quantity"].sum()) if not sales.empty else 0
    stock_units = int(products["stock"].sum()) if not products.empty else 0
    low_stock = int((products["stock"] <= 10).sum()) if not products.empty else 0

    c1,c2,c3,c4 = st.columns(4)
    with c1: metric_card("Total Revenue", money(total_revenue), "Lifetime sales value")
    with c2: metric_card("Total Orders", f"{total_orders:,}", "Recorded transactions")
    with c3: metric_card("Units Sold", f"{units_sold:,}", "Total quantity sold")
    with c4: metric_card("Low Stock Items", f"{low_stock}", "Products with 10 or fewer units")

    st.write("")
    left, right = st.columns([1.55,1])
    with left:
        st.subheader("📈 Revenue Trend")
        if not sales.empty:
            trend = sales.groupby(sales["sale_date"].dt.date, as_index=False)["total"].sum()
            trend.columns = ["Date","Revenue"]
            fig = px.area(trend, x="Date", y="Revenue", markers=True,
                          color_discrete_sequence=["#7c75ff"])
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10,r=10,t=20,b=10),
                              yaxis_title="Revenue (₹)", xaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Add sales to see the revenue trend.")
    with right:
        st.subheader("🧩 Revenue by Category")
        if not sales.empty and not products.empty:
            cat = sales.merge(products[["product_id","category"]], on="product_id", how="left")
            cat = cat.groupby("category", as_index=False)["total"].sum()
            fig = px.pie(cat, names="category", values="total", hole=.62,
                         color_discrete_sequence=["#7c75ff","#20c6bd","#ffb86b","#ef6b9a","#70a6ff"])
            fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                              margin=dict(l=5,r=5,t=15,b=5), legend_title="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Category chart will appear after sales are recorded.")

    st.subheader("⚡ Inventory Snapshot")
    if not products.empty:
        inv = products[["name","category","stock","price"]].copy()
        inv["Stock Status"] = inv["stock"].apply(lambda x: "Low stock" if x <= 10 else "Healthy")
        st.dataframe(inv.rename(columns={"name":"Product","category":"Category","stock":"Available Stock","price":"Price (₹)"}),
                     use_container_width=True, hide_index=True)
    else:
        st.info("No products available.")

# ---------------- PRODUCTS ----------------
elif page == "Products & Inventory":
    st.subheader("📦 Product & Inventory Management")
    tab1, tab2 = st.tabs(["➕ Add Product", "📋 Product List / Update"])
    with tab1:
        with st.form("add_product_form", clear_on_submit=True):
            a,b = st.columns(2)
            pid = a.text_input("Product ID", placeholder="e.g. P108")
            name = b.text_input("Product Name")
            category = a.selectbox("Category", ["Electronics","Fashion","Accessories","Home & Living","Grocery","Other"])
            price = b.number_input("Selling Price (₹)", min_value=0.0, value=499.0, step=50.0)
            stock = a.number_input("Opening Stock", min_value=0, value=10, step=1)
            submitted = st.form_submit_button("＋ Save Product", use_container_width=True)
            if submitted:
                if not pid.strip() or not name.strip():
                    st.error("Please enter Product ID and Product Name.")
                else:
                    try:
                        with get_connection() as conn:
                            conn.execute("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
                                         (pid.strip().upper(),name.strip(),category,float(price),int(stock),date.today().isoformat()))
                            conn.commit()
                        st.success("Product added successfully!")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("This Product ID already exists. Use a different ID.")
    with tab2:
        products = load_products()
        if not products.empty:
            st.dataframe(products.rename(columns={"product_id":"Product ID","name":"Product","category":"Category",
                                                  "price":"Price (₹)","stock":"Stock","created_at":"Added On"}),
                         use_container_width=True, hide_index=True)
            st.markdown("**Update stock or price**")
            selected = st.selectbox("Select Product", products["product_id"].tolist(),
                                    format_func=lambda x: f"{x} — {products.loc[products.product_id==x,'name'].iloc[0]}")
            current = products[products.product_id == selected].iloc[0]
            with st.form("update_product_form"):
                x,y = st.columns(2)
                new_price = x.number_input("New Price (₹)", min_value=0.0, value=float(current["price"]), step=10.0)
                new_stock = y.number_input("New Stock", min_value=0, value=int(current["stock"]), step=1)
                update = st.form_submit_button("Update Product")
                if update:
                    with get_connection() as conn:
                        conn.execute("UPDATE products SET price=?, stock=? WHERE product_id=?",
                                     (float(new_price),int(new_stock),selected))
                        conn.commit()
                    st.success("Product updated.")
                    st.rerun()
            if st.button("🗑️ Delete Selected Product"):
                with get_connection() as conn:
                    conn.execute("DELETE FROM products WHERE product_id=?", (selected,))
                    conn.commit()
                st.warning("Product deleted. Existing sales history is retained.")
                st.rerun()
        else:
            st.info("Add your first product using the Add Product tab.")

# ---------------- RECORD SALE ----------------
elif page == "Record a Sale":
    st.subheader("🧾 Record Customer Purchase")
    products = load_products()
    if products.empty:
        st.warning("Please add a product before recording a sale.")
    else:
        with st.form("sale_form", clear_on_submit=True):
            product_id = st.selectbox("Choose Product", products["product_id"].tolist(),
                format_func=lambda x: f"{x} — {products.loc[products.product_id==x,'name'].iloc[0]} (Stock: {int(products.loc[products.product_id==x,'stock'].iloc[0])})")
            selected_product = products[products.product_id == product_id].iloc[0]
            st.info(f"Unit price: {money(float(selected_product['price']))}  |  Available stock: {int(selected_product['stock'])}")
            col1,col2 = st.columns(2)
            quantity = col1.number_input("Quantity", min_value=1, max_value=max(1,int(selected_product["stock"])), value=1, step=1)
            customer = col2.text_input("Customer Name", placeholder="Optional")
            payment = col1.selectbox("Payment Method", ["UPI","Cash","Card","Online"])
            sale_day = col2.date_input("Sale Date", value=date.today())
            total = float(selected_product["price"]) * int(quantity)
            st.markdown(f"### Total Amount: **{money(total)}**")
            save_sale = st.form_submit_button("✓ Confirm Sale", use_container_width=True)
            if save_sale:
                if int(selected_product["stock"]) < int(quantity):
                    st.error("Not enough stock available.")
                else:
                    with get_connection() as conn:
                        conn.execute("""INSERT INTO sales
                            (product_id,product_name,quantity,unit_price,total,customer,payment,sale_date)
                            VALUES (?,?,?,?,?,?,?,?)""",
                            (product_id,selected_product["name"],int(quantity),float(selected_product["price"]),
                             total,customer.strip() or "Walk-in Customer",payment,sale_day.isoformat()))
                        conn.execute("UPDATE products SET stock=stock-? WHERE product_id=?",
                                     (int(quantity),product_id))
                        conn.commit()
                    st.success(f"Sale saved! {money(total)} recorded and stock updated.")
                    st.rerun()

# ---------------- ANALYTICS ----------------
elif page == "Sales Analytics":
    st.subheader("📊 Business Intelligence & Data Analysis")
    sales = load_sales()
    products = load_products()
    if sales.empty:
        st.info("No sales data available. Record sales first.")
    else:
        sales["sale_date"] = pd.to_datetime(sales["sale_date"], errors="coerce")
        start_date = st.date_input("From Date", value=(date.today()-timedelta(days=30)), key="analytics_start")
        end_date = st.date_input("To Date", value=date.today(), key="analytics_end")
        filtered = sales[(sales["sale_date"].dt.date >= start_date) & (sales["sale_date"].dt.date <= end_date)]
        if start_date > end_date:
            st.error("From Date should be before To Date.")
        else:
            rev = filtered["total"].sum()
            orders = len(filtered)
            qty = int(filtered["quantity"].sum())
            avg = rev/orders if orders else 0
            a,b,c,d = st.columns(4)
            with a: metric_card("Selected Revenue",money(rev),"For selected date range")
            with b: metric_card("Orders",f"{orders}","Transactions")
            with c: metric_card("Items Sold",f"{qty}","Units")
            with d: metric_card("Average Order",money(avg),"Revenue ÷ orders")

            st.markdown("---")
            l,r = st.columns(2)
            with l:
                st.markdown("#### Revenue by Product")
                prod = filtered.groupby("product_name",as_index=False)["total"].sum().sort_values("total",ascending=False)
                fig = px.bar(prod,x="product_name",y="total",text_auto=".2s",
                             color="total",color_continuous_scale="Purples")
                fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",
                                  plot_bgcolor="rgba(0,0,0,0)",xaxis_title="",yaxis_title="Revenue (₹)",
                                  coloraxis_showscale=False,margin=dict(l=5,r=5,t=20,b=5))
                st.plotly_chart(fig,use_container_width=True)
            with r:
                st.markdown("#### Payment Method Analysis")
                pay = filtered.groupby("payment",as_index=False)["total"].sum()
                fig = px.pie(pay,names="payment",values="total",hole=.55,
                             color_discrete_sequence=["#7c75ff","#20c6bd","#ffb86b","#ef6b9a"])
                fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",
                                  margin=dict(l=5,r=5,t=20,b=5))
                st.plotly_chart(fig,use_container_width=True)

            st.markdown("#### Daily Sales Analysis")
            daily = filtered.groupby(filtered["sale_date"].dt.date,as_index=False)["total"].sum()
            daily.columns=["Date","Revenue"]
            fig = px.line(daily,x="Date",y="Revenue",markers=True,
                          color_discrete_sequence=["#20c6bd"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)",xaxis_title="",yaxis_title="Revenue (₹)")
            st.plotly_chart(fig,use_container_width=True)

            st.markdown("#### Key Business Insights")
            if not filtered.empty:
                best = filtered.groupby("product_name")["total"].sum().idxmax()
                best_revenue = filtered.groupby("product_name")["total"].sum().max()
                top_payment = filtered.groupby("payment")["total"].sum().idxmax()
                low = products[products["stock"] <= 10]["name"].tolist()
                i,j = st.columns(2)
                with i:
                    st.success(f"🏆 Best revenue-generating product: **{best}** ({money(best_revenue)})")
                    st.info(f"💳 Most used payment method by revenue: **{top_payment}**")
                with j:
                    if low:
                        st.warning("📦 Reorder suggestion: " + ", ".join(low))
                    else:
                        st.success("Inventory levels look healthy.")
            else:
                st.warning("No sales found in this date range.")

            st.download_button("⬇️ Download Filtered Sales CSV",
                               data=filtered.to_csv(index=False).encode("utf-8"),
                               file_name="smart_store_sales_analysis.csv",
                               mime="text/csv",use_container_width=True)

# ---------------- SALES HISTORY ----------------
elif page == "Sales History":
    st.subheader("🗂️ Transaction History")
    sales = load_sales()
    if sales.empty:
        st.info("No transactions recorded yet.")
    else:
        search = st.text_input("Search by product, customer or payment method")
        view = sales.copy()
        if search.strip():
            mask = view.astype(str).apply(lambda col: col.str.contains(search,case=False,na=False)).any(axis=1)
            view = view[mask]
        st.dataframe(view.rename(columns={"sale_id":"Sale ID","product_id":"Product ID","product_name":"Product",
            "quantity":"Quantity","unit_price":"Unit Price (₹)","total":"Total (₹)","customer":"Customer",
            "payment":"Payment","sale_date":"Date"}),use_container_width=True,hide_index=True)
        st.download_button("⬇️ Export All Sales CSV",data=sales.to_csv(index=False).encode("utf-8"),
                           file_name="smart_store_all_sales.csv",mime="text/csv")
        st.caption(f"Showing {len(view)} of {len(sales)} transactions.")

st.markdown("---")
st.caption("NEXUS Smart Store Management System • Built with Python, Streamlit, SQLite, Pandas and Plotly")
