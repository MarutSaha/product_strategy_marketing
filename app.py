import streamlit as st
from agent import analyze_product_strategy

st.set_page_config(page_title="Marketing Research Agent", page_icon="📈", layout="wide")

st.title("📈 Marketing Strategy Research Agent")
st.markdown("Enter a product or service name to generate a comprehensive marketing analysis.")

with st.sidebar:
    st.header("About")
    st.info(
        "This agent uses DuckDuckGo to search the web for the latest context about your product, "
        "and then leverages Google's Gemini AI to analyze it across 4 key marketing frameworks:\n\n"
        "1. Product Classification\n"
        "2. Customer Value Hierarchy\n"
        "3. Product Hierarchy\n"
        "4. Differentiation Strategy"
    )

product_name = st.text_input("Product or Service Name", placeholder="e.g., Apple Vision Pro, Notion, Tesla Model 3")

if st.button("Analyze", type="primary") and product_name:
    with st.spinner(f"Gathering web context and analyzing '{product_name}'..."):
        try:
            analysis = analyze_product_strategy(product_name)
            
            st.success("Analysis Complete!")
            
            st.header(f"Analysis for: {analysis.product_name}")
            st.write(f"**Brief Context:** {analysis.summary_context}")
            
            st.divider()

            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("1. Product Classification")
                st.write(f"**Durability & Tangibility:** {analysis.classification.durability_and_tangibility}")
                st.write(f"**Consumer Goods Classification:** {analysis.classification.consumer_goods_classification}")
                st.info(f"**Explanation:** {analysis.classification.explanation}")
                
            with col2:
                st.subheader("2. Customer Value Hierarchy")
                st.write(f"**Core Benefit:** {analysis.value_hierarchy.core_benefit}")
                st.write(f"**Basic Product:** {analysis.value_hierarchy.basic_product}")
                st.write(f"**Expected Product:** {analysis.value_hierarchy.expected_product}")
                st.write(f"**Augmented Product:** {analysis.value_hierarchy.augmented_product}")
                st.write(f"**Potential Product:** {analysis.value_hierarchy.potential_product}")

            st.divider()

            col3, col4 = st.columns(2)
            
            with col3:
                st.subheader("3. Product Hierarchy")
                st.write(f"**Need Family:** {analysis.product_hierarchy.need_family}")
                st.write(f"**Product Family:** {analysis.product_hierarchy.product_family}")
                st.write(f"**Product Class:** {analysis.product_hierarchy.product_class}")
                st.write(f"**Product Line:** {analysis.product_hierarchy.product_line}")
                st.write(f"**Product Type:** {analysis.product_hierarchy.product_type}")
                st.write(f"**Item:** {analysis.product_hierarchy.item}")
                
            with col4:
                st.subheader("4. Differentiation Strategy")
                with st.expander("View Detailed Differentiation Attributes", expanded=True):
                    st.write(f"- **Form:** {analysis.differentiation.form}")
                    st.write(f"- **Features:** {analysis.differentiation.features}")
                    st.write(f"- **Performance Quality:** {analysis.differentiation.performance_quality}")
                    st.write(f"- **Conformance Quality:** {analysis.differentiation.conformance_quality}")
                    st.write(f"- **Durability:** {analysis.differentiation.durability}")
                    st.write(f"- **Reliability:** {analysis.differentiation.reliability}")
                    st.write(f"- **Repairability:** {analysis.differentiation.repairability}")
                    st.write(f"- **Style:** {analysis.differentiation.style}")
                    st.write(f"- **Design:** {analysis.differentiation.design}")
                
                st.subheader("Recommended Moves")
                for move in analysis.differentiation.recommended_moves:
                    st.write(f"- {move}")

        except Exception as e:
            st.error(f"Evaluating the product failed. Error: {str(e)}")
            st.warning("Please ensure your GEMINI_API_KEY is correctly set in the .env file.")
