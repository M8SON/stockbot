"""
Local testing - no cloud needed
"""
from agent import StockNewsAgent
from loguru import logger

def main():
    print("\n" + "="*70)
    print("LOCAL TEST - Market News Check")
    print("="*70 + "\n")
    
    try:
        agent = StockNewsAgent()
        result = agent.run_check(check_number=2)
        
        print("\n" + "="*70)
        print("GENERATED POST:")
        print("="*70)
        print(result['post_text'])
        print("\n" + "="*70)
        print(f"Tokens: {result['usage']['input_tokens']} in, {result['usage']['output_tokens']} out")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}\n")

if __name__ == "__main__":
    main()