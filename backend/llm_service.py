import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

def summarize_bug(anomalies):
    """
    Uses Google Gemini to summarize the detected anomalies into a bug report.
    """
    if not anomalies:
        return None, None

    # Prepare context for LLM
    context = "Detected Anomalies in TIA Portal Video:\n"
    for anomaly in anomalies:
        context += f"- Frame {anomaly['frame_index']}: {anomaly['reason']}\n"
        context += f"  Extracted Text: {anomaly['text'][:200]}...\n" # Truncate text
    
    prompt = f"""
    You are an expert QA engineer analyzing logs from TIA Portal (Siemens automation software).
    Based on the following detected anomalies from a video recording, generate a concise bug title and a detailed bug description.
    
    {context}
    
    Format the output as:
    Title: [Bug Title]
    Description: [Bug Description]
    """
    
    try:
        # Use Gemini API
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        content = response.text
        
        # Simple parsing (robustness can be improved)
        lines = content.split('\n')
        title = "Unknown Bug"
        description = ""
        
        for line in lines:
            if line.startswith("Title:"):
                title = line.replace("Title:", "").strip()
            elif line.startswith("Description:"):
                description = line.replace("Description:", "").strip()
            else:
                description += line + "\n"
                
        return title, description.strip()
        
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        return "Error Analyzing Video", f"Failed to generate summary: {str(e)}"
