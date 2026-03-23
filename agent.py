"""
Claude API agent with web search tool
"""
import anthropic
import os
from datetime import datetime
from loguru import logger
from dotenv import load_dotenv
from search_tools import web_search, format_search_results
import json

load_dotenv()

# Define the web_search tool for Claude
SEARCH_TOOL = {
    "name": "web_search",
    "description": "Search the web for current information. Use this to find stock prices, market news, earnings reports, and financial data.",
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query (e.g. 'Tesla stock price today', 'oil prices October 2025')"
            }
        },
        "required": ["query"]
    }
}

class StockNewsAgent:
    def __init__(self):
        api_key = os.environ.get('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not found")
        
        self.client = anthropic.Anthropic(api_key=api_key)
        logger.info("Claude client initialized with web search tool")
    
    def run_check(self, check_number: int) -> dict:
        """Run market check with tool use"""
        
        logger.info(f"Running check #{check_number}")
        
        # Build initial prompt
        prompt = self._build_prompt(check_number)
        
        messages = [{"role": "user", "content": prompt}]
        
        # Tool use loop
        max_iterations = 20
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            # Call Claude with tools
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=16000,
                tools=[SEARCH_TOOL],
                messages=messages
            )
            
            # Check if Claude wants to use tools
            if response.stop_reason == "tool_use":
                # Process tool calls
                tool_results = []
                
                for block in response.content:
                    if block.type == "tool_use":
                        tool_name = block.name
                        tool_input = block.input
                        
                        logger.info(f"Tool call: {tool_name}({tool_input['query']})")
                        
                        # Execute search
                        results = web_search(tool_input['query'])
                        formatted = format_search_results(results)
                        
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": formatted
                        })
                
                # Add assistant message and tool results to conversation
                messages.append({"role": "assistant", "content": response.content})
                messages.append({"role": "user", "content": tool_results})
                
            else:
                # Claude is done, extract final response
                output_text = ""
                for block in response.content:
                    if block.type == "text":
                        output_text += block.text
                
                post_text = self._extract_post(output_text)
                
                result = {
                    "timestamp": datetime.now().isoformat(),
                    "check_number": check_number,
                    "post_text": post_text,
                    "raw_output": output_text,
                    "usage": {
                        "input_tokens": response.usage.input_tokens,
                        "output_tokens": response.usage.output_tokens
                    }
                }
                
                logger.info(f"Check complete - {iteration} iterations, {response.usage.output_tokens} tokens")
                
                return result
        
        # Max iterations reached
        logger.warning("Max tool use iterations reached")
        return {
            "timestamp": datetime.now().isoformat(),
            "check_number": check_number,
            "post_text": "ERROR: Max tool calls reached",
            "raw_output": "",
            "usage": {"input_tokens": 0, "output_tokens": 0}
        }
    
    def _build_prompt(self, check_number: int) -> str:
        """Build organic discovery prompt"""
    
        current_time = datetime.now().strftime('%I:%M %p ET, %B %d, %Y')
    
        prompt = f"""Market analyst Check #{check_number} at {current_time}

You have web_search tool to find current market data.

MANDATORY SECTORS TO SCAN:
1. Energy: Oil/gas/renewable prices and related stocks
2. Materials: Metal/mineral prices and mining stocks
3. Technology: Semiconductors, AI, software stocks
4. Financial/Policy: Fed decisions, inflation data, Treasury actions
5. Defense/Geopolitics: Sanctions, military, trade policy

OPTIONAL (only if major headlines): Crypto, Healthcare, Consumer, Industrials

TRIGGER THRESHOLDS - Report if ANY met TODAY:
- Single stock move >10% TODAY
- Commodity price move >5% TODAY
- Sector move >5% TODAY (multiple stocks together)
- Government/Regulatory action
- Earnings surprise >10% vs estimates
- M&A announcement >$500M
- Production disruption

CRITICAL: Focus ONLY on TODAY's price moves. Ignore YTD, weekly, monthly performance.

DISCOVERY PROCESS:
1. Search broadly: "stock market news today {current_time.split(',')[1]}" + "biggest stock movers today"
2. Identify which sectors/commodities are moving TODAY from results
3. Deep dive ONLY on stories that appear significant from broad scan
4. For each moving sector, search that sector specifically
5. Verify price data with targeted searches
6. Stop searching if nothing meets trigger thresholds

Do NOT search for specific tickers unless they appear in your broad scan results.
Do NOT search for historical events - follow TODAY's news flow.

SKIP:
- YTD or historical performance
- Single stock moves <10%
- Sector/commodity moves <5%
- Yesterday's news
- Speculation

OUTPUT FORMAT:

SCAN SUMMARY:
TRIGGERS HIT TODAY: [list ALL stories meeting thresholds]
CHECKED BUT BELOW THRESHOLD: [stories that didn't qualify]

---

POST (STRICT 280 CHARACTER LIMIT):

Write ONE tweet under 280 characters that includes ALL stories meeting trigger thresholds.

PRIORITY ORDER (fit as many as possible):
1. Government/regulatory action (always include)
2. Commodity moves >5% (always include)
3. Stock moves >10% (include largest, then others if room)
4. Sector moves >5% (include if room)

RULES FOR 280 CHARACTER POSTS:
- Include ALL triggered stories, not just one
- Use tickers with dollar sign: $INTC not Intel
- Abbreviate: billion=B, million=M, versus=vs, estimate=est, percent=%
- Remove filler: the, approximately, around, announced, reported
- Separate stories with periods or semicolons
- Source at end if room allows

STRUCTURE FOR MULTIPLE STORIES:
[Biggest story]. [Second story]. [Third story if room]. [Source]

EXAMPLES (all under 280 chars with multiple triggers):

Example 1 - Two major stories:
$INTC up 11% on Q3 beat: EPS 23 cents vs 1 cent est, rev $13.65B vs $13.14B. Oil up 6% on US sanctions vs Russia's Rosneft/Lukoil. WTI $62, Brent $66. CNBC Bloomberg

Example 2 - Three stories:
$INTC up 11% on Q3 beat, EPS 23 cents vs 1 cent. Oil up 6% on Russia sanctions, WTI $62. $TSLA down 12% missing Q3 rev $25B vs $26.5B est. Bloomberg

Example 3 - Stock + commodity + sector:
Oil up 7% on Middle East tensions, WTI $68. Gold up 5% to $2,100. Defense stocks rally: $LMT up 6%, $RTX up 5%, $NOC up 4% on increased spending. Reuters

Example 4 - Government action + effects:
Fed cuts rates 50bps, biggest since 2020. $JPM up 8%, $BAC up 7%, $C up 6% on improved lending outlook. 10yr Treasury yield drops to 3.2%. Bloomberg

COMPRESSION STRATEGIES WHEN NEEDED:
- Combine related moves: "Energy stocks rally: $XOM up 6%, $CVX up 5%" 
- Drop least important details: YTD performance, secondary metrics
- Shorten catalysts: "Q3 beat" instead of "third quarter earnings beat estimates"
- Use semicolons to separate stories efficiently
- Drop source if needed to fit all triggers

BEFORE POSTING:
1. Count all stories meeting thresholds from your scan
2. Draft tweet including ALL threshold stories
3. Count characters including spaces
4. If over 280, compress using strategies above
5. Final check: Did you include every story that met thresholds?

If NO triggers met today: "QUIET CHECK - No significant moves meeting thresholds today"

Start by searching broadly for what is ACTUALLY moving in markets today.
"""
    
        return prompt
    
    def _extract_post(self, output_text: str) -> str:
        """Extract post from output"""
        
        if "POST:" in output_text:
            post_section = output_text.split("POST:")[1]
            
            if "Sources:" in post_section:
                post_text = post_section.split("Sources:")[0].strip()
                sources = post_section.split("Sources:")[1].split("\n")[0].strip()
                post_text = f"{post_text}\n\nSources: {sources}"
            else:
                post_text = post_section.strip()
            
            return post_text
        
        if "TRIGGERS:" in output_text:
            return output_text.split("TRIGGERS:")[1].strip()
        
        return output_text.strip()