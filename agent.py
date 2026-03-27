import os
from typing import List
from pydantic import BaseModel, Field
from duckduckgo_search import DDGS
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Define Pydantic models for the structured output
class CustomerValueHierarchy(BaseModel):
    core_benefit: str = Field(description="The fundamental service or benefit the customer is really buying.")
    basic_product: str = Field(description="The basic product that provides the core benefit.")
    expected_product: str = Field(description="A set of attributes and conditions buyers normally expect when they purchase this product.")
    augmented_product: str = Field(description="Additional services and benefits that distinguish the company's offer from competitors.")
    potential_product: str = Field(description="All the possible augmentations and transformations the product might undergo in the future.")

class ProductClassification(BaseModel):
    durability_and_tangibility: str = Field(description="Classification based on durability and tangibility (e.g., non-durable goods, durable goods, services).")
    consumer_goods_classification: str = Field(description="Classification based on consumer shopping habits (e.g., convenience, shopping, specialty, unsought goods). If it's B2B, specify industrial goods classification.")
    explanation: str = Field(description="A brief explanation for these classifications.")

class DifferentiationStrategy(BaseModel):
    form: str = Field(description="Size, shape, or physical structure.")
    features: str = Field(description="Characteristics that supplement the basic function.")
    performance_quality: str = Field(description="The level at which the product's primary characteristics operate.")
    conformance_quality: str = Field(description="The degree to which all produced units are identical and meet promised specifications.")
    durability: str = Field(description="A measure of the product's expected operating life.")
    reliability: str = Field(description="A measure of the probability that a product will not malfunction or fail within a specified time period.")
    repairability: str = Field(description="A measure of the ease of fixing a product when it malfunctions or fails.")
    style: str = Field(description="The product's look and feel to the buyer.")
    design: str = Field(description="The totality of features that affect the way a product looks, feels, and functions to a consumer.")
    recommended_moves: List[str] = Field(description="2-3 specific recommendations on how the company should differentiate this product going forward.")

class ProductHierarchy(BaseModel):
    need_family: str = Field(description="The core need that underlies the existence of a product family.")
    product_family: str = Field(description="All the product classes that can satisfy a core need with reasonable effectiveness.")
    product_class: str = Field(description="A group of products within the product family recognized as having a certain functional coherence.")
    product_line: str = Field(description="A group of products within a product class that are closely related.")
    product_type: str = Field(description="A group of items within a product line that share one of several possible forms of the product.")
    item: str = Field(description="A distinct unit within a brand or product line distinguishable by size, price, appearance, or some other attribute.")

class MarketingAnalysis(BaseModel):
    product_name: str
    summary_context: str = Field(description="A brief summary of what the product is, based on the provided search context.")
    classification: ProductClassification
    value_hierarchy: CustomerValueHierarchy
    differentiation: DifferentiationStrategy
    product_hierarchy: ProductHierarchy

def search_web_for_product(product_name: str) -> str:
    """Searches the web for recent info about the product to provide context."""
    try:
        results = DDGS().text(f"{product_name} product analysis review news", max_results=5)
        context = ""
        for i, res in enumerate(results):
            context += f"Source {i+1}: {res.get('title')}\nSnippet: {res.get('body')}\n\n"
        return context
    except Exception as e:
        return f"Error gathering web context: {str(e)}"

def analyze_product_strategy(product_name: str) -> MarketingAnalysis:
    """Fetches web context and uses Gemini to analyze the product according to marketing frameworks."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        raise ValueError("GEMINI_API_KEY environment variable is not set. Please set it in the .env file.")

    client = genai.Client(api_key=api_key)
    
    # 1. Search the web
    web_context = search_web_for_product(product_name)
    
    # 2. Prompt Gemini
    prompt = f"""
    You are an expert marketing strategist. 
    A user wants a comprehensive marketing analysis for the product or service: '{product_name}'.
    
    Here is some recent web context gathered about this product:
    ---
    {web_context}
    ---
    
    Based on your existing knowledge and the provided context, please analyze the product using the following marketing frameworks:
    1. Product Classification (based on durability, tangibility, and consumer/industrial use)
    2. Customer Value Hierarchy (Core benefit, Basic, Expected, Augmented, Potential)
    3. Product Hierarchy (Need family, Product family, Class, Line, Type, Item)
    4. Product or Service Differentiation (Form, features, performance, conformance, durability, reliability, repairability, style, design, and recommended moves)
    
    Be objective, precise, and strategic in your analysis. If the product is entirely new or obscure, use the context to infer the best possible marketing categorizations.
    """
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config={
            'response_mime_type': 'application/json',
            'response_schema': MarketingAnalysis,
            'temperature': 0.2
        },
    )
    
    # The response is validated as JSON against the schema. We can parse it into the Pydantic model.
    return MarketingAnalysis.model_validate_json(response.text)
