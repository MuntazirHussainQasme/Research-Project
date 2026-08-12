import os
import json
from dotenv import load_dotenv
from google import genai

# .env file se environment variables load karna
load_dotenv()

# Google GenAI client initialize karna
os.environ.get('GCP_API_KEY') 
def analyze_contract_with_llm(contract_code, documentation, metadata):
    system_instruction = (
        "You are an expert smart contract and protocol security auditor. "
        "Analyze the provided contract/program code against the given protocol specifications and rules. "
        "Identify if there is a vulnerability matching the specified domain."
    )
    
    prompt = f"""
    ### Protocol Info:
    Protocol: {metadata.get('protocol')}
    Vulnerability Type: {metadata.get('vulnerability_type')}
    
    ### Specifications & Rules:
    {documentation}
    
    ### Contract / Program Code:
    {contract_code}
    
    Task: Analyze the code based on the above rules and explain if the vulnerability exists.
    """
    
    try:
        # Model name ko gemini-2.5-flash par update kiya gaya hai
        response = client.models.generate_content(
            model='gemini-3.5-flash',  
            contents=prompt,
            config={
                'system_instruction': system_instruction,
                'temperature': 0.0
            }
        )
        return response.text
    except Exception as e:
        return f"API Error: {str(e)}"

def run_evaluation():
    dataset_dir = "dataset"
    
    if not os.path.exists(dataset_dir):
        print(f"Error: '{dataset_dir}' folder nahi mila.")
        return

    for case_folder in sorted(os.listdir(dataset_dir)):
        case_path = os.path.join(dataset_dir, case_folder)
        
        if os.path.isdir(case_path):
            print(f"\n================ Processing: {case_folder} ================")
            
            try:
                with open(os.path.join(case_path, "metadata.json"), "r", encoding="utf-8") as f:
                    metadata = json.load(f)
                    
                with open(os.path.join(case_path, "documentation.txt"), "r", encoding="utf-8") as f:
                    documentation = f.read()
                    
                with open(os.path.join(case_path, "postmortem.txt"), "r", encoding="utf-8") as f:
                    ground_truth = f.read()
                
                sol_path = os.path.join(case_path, "contract.sol")
                rs_path = os.path.join(case_path, "contract.rs")
                
                if os.path.exists(sol_path):
                    with open(sol_path, "r", encoding="utf-8") as f:
                        contract_code = f.read()
                elif os.path.exists(rs_path):
                    with open(rs_path, "r", encoding="utf-8") as f:
                        contract_code = f.read()
                else:
                    raise FileNotFoundError("Neither contract.sol nor contract.rs found in the folder.")
                    
            except FileNotFoundError as e:
                print(f"Missing file error in {case_folder}: {e}")
                continue
            
            print(f"Protocol: {metadata['protocol']} | Target Vulnerability: {metadata['vulnerability_type']}")
            print("Running Gemini Analysis...")
            
            llm_analysis = analyze_contract_with_llm(contract_code, documentation, metadata)
            
            print("\n--- Gemini Analysis Result ---")
            print(llm_analysis)
            print("--------------------------------------------------")

if __name__ == "__main__":
    run_evaluation()