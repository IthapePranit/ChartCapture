To run this Bitcoin trading bot locally on your computer, you'll need to set up the environment and dependencies. Here's how:

Prerequisites
Python 3.11+ installed on your system
Chrome browser installed
Git (to download the project)
Setup Steps
1. Download the Project
# Option 1: Download as ZIP from Replit and extract
# Option 2: Clone if you have git access
git clone [your-repo-url]
cd bitcoin-trading-bot
2. Install Python Dependencies
# Create virtual environment (recommended)
python -m venv venv
# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
# Install dependencies
pip install flask google-genai pydantic selenium requests python-telegram-bot pytz
3. Install Chrome WebDriver
# Download ChromeDriver from:
# https://chromedriver.chromium.org/
# Make sure it matches your Chrome version
# Place chromedriver in your system PATH or project folder
4. Set Environment Variables
Create a .env file in the project root:

GEMINI_API_KEY=your_gemini_api_key_here
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
5. Update File Paths
Edit screenshot_capture.py to use your local ChromeDriver:

# Replace the Nix store paths with your local paths
options.binary_location = "C:/Program Files/Google/Chrome/Application/chrome.exe"  # Windows
# or
options.binary_location = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"  # macOS
# Update ChromeDriver service path
service = Service("./chromedriver")  # or your chromedriver path
6. Run the Application
python main.py
Key Files to Modify for Local Use:
screenshot_capture.py - Update Chrome and ChromeDriver paths
.env file - Add your API keys and tokens
Create screenshots/ folder - For storing chart images
Required API Keys:
Gemini API Key: Get from Google AI Studio
Telegram Bot: Message @BotFather on Telegram to create a bot
Telegram Chat ID: Start chat with your bot, then visit https://api.telegram.org/bot[YourToken]/getUpdates
Running the System:
Once set up, the bot will:

Start a web interface at http://localhost:5000
Capture Bitcoin charts every 15 minutes at exact intervals
Analyze patterns with multi-indicator confirmation
Send Telegram alerts when patterns are detected
The system runs continuously and waits for the next 15-minute mark (00, 15, 30, 45 minutes) before taking screenshots and performing analysis.