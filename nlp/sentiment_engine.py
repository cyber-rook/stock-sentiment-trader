import pandas as pd
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

print("Loading FinBERT Model... (This might take a moment on the first run)")
# Load the pre-trained financial sentiment model from Hugging Face
model_name = "ProsusAI/finbert"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)

# Create an NLP classification pipeline
nlp_pipeline = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)

def analyze_sentiment(text_input):
    """
    Handles both a single string or a list of strings.
    Returns a tuple (label, score) if a single string is passed,
    or a list of dictionaries if a list of strings is passed.
    """
    # If it's a single headline string, wrap it in a list for the pipeline
    is_single_string = isinstance(text_input, str)
    if is_single_string:
        text_list = [text_input]
    else:
        text_list = text_input

    results = nlp_pipeline(text_list)
    
    cleaned_results = []
    for text, res in zip(text_list, results):
        cleaned_results.append({
            "text": text,
            "sentiment": res['label'].lower(),     # positive, negative, or neutral
            "confidence": round(float(res['score']), 4)
        })
        
    # Return exactly what the orchestrator expects based on the input type
    if is_single_string:
        return cleaned_results[0]["sentiment"], cleaned_results[0]["confidence"]
        
    return cleaned_results

if __name__ == "__main__":
    # Mock data mimicking actual headlines/social media posts about stocks
    mock_posts = [
        "NVDA is absolutely crushing earnings, buying more calls tomorrow morning!",
        "TSLA stock plummets as delivery numbers miss expectations drastically.",
        "Apple is holding a standard meeting regarding their new store layouts.",
        "AMD is showing steady consolidated growth but nothing major yet."
    ]
    
    print("\nRunning NLP Analysis on Mock Data...")
    analysis_output = analyze_sentiment(mock_posts)
    
    # Convert to a Pandas DataFrame to cleanly display it as a table
    df = pd.DataFrame(analysis_output)
    print("\n--- Sentiment Results ---")
    print(df.to_string(index=False))