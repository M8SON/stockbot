"""
Cloud Run Job - Scheduled stock market news bot
Runs 3x daily, posts to X if significant news found
"""
import os
import sys
from loguru import logger
from agent import StockNewsAgent
from twitter import post_to_twitter

def main():
    """Main entry point"""
    
    # Get check number from environment
    check_number = int(os.environ.get('CHECK_NUMBER', '1'))
    check_labels = {1: "Pre-Market", 2: "Mid-Day", 3: "Market Close"}
    
    logger.info(f"Starting {check_labels.get(check_number, 'Unknown')} check #{check_number}")
    
    try:
        # Run Claude research
        agent = StockNewsAgent()
        result = agent.run_check(check_number)
        
        post_text = result.get('post_text', '')
        
        # Check if there's something to post
        if post_text and "QUIET CHECK" not in post_text:
            logger.info(f"Post generated:\n{post_text}")
            
            # Post to Twitter
            tweet_id = post_to_twitter(post_text)
            
            if tweet_id:
                logger.info(f"✅ Posted to X: https://twitter.com/user/status/{tweet_id}")
            else:
                logger.warning("⚠️ Twitter posting failed")
            
        else:
            logger.info("✅ No significant market moves - skipping post")
        
        # Log token usage
        logger.info(f"Tokens: {result['usage']['input_tokens']} in, {result['usage']['output_tokens']} out")
        
        return 0
        
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())