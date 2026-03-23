"""
Twitter/X API posting
"""
import os
import tweepy
from loguru import logger

def post_to_twitter(post_text: str) -> str:
    """
    Post to X/Twitter
    
    Args:
        post_text: Text to post
    
    Returns:
        tweet_id: ID of posted tweet, or None if failed
    """
    
    # UNCOMMENT THIS BLOCK WHEN READY TO GO LIVE:
    """
    try:
        # Initialize Twitter API v2
        client = tweepy.Client(
            consumer_key=os.environ.get('TWITTER_API_KEY'),
            consumer_secret=os.environ.get('TWITTER_API_SECRET'),
            access_token=os.environ.get('TWITTER_ACCESS_TOKEN'),
            access_token_secret=os.environ.get('TWITTER_ACCESS_SECRET')
        )
        
        # Post tweet
        response = client.create_tweet(text=post_text)
        tweet_id = response.data['id']
        
        logger.info(f"Posted tweet: {tweet_id}")
        return tweet_id
        
    except Exception as e:
        logger.error(f"Twitter posting failed: {str(e)}")
        return None
    """
    
    # TESTING MODE - just log it
    logger.info("=" * 70)
    logger.info("TWITTER POSTING DISABLED (testing mode)")
    logger.info("Would post:")
    logger.info("-" * 70)
    logger.info(post_text)
    logger.info("=" * 70)
    return "test-tweet-id"