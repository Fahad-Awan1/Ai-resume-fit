import os
from groq import Groq, GroqError
from dotenv import load_dotenv

# Load environment variables from the .env file in the current directory
load_dotenv()

print("--- Groq API Key Test ---")

# 1. Check if the API key is being loaded from the .env file
api_key = os.environ.get("GROQ_API_KEY")

if not api_key:
    print("❌ ERROR: GROQ_API_KEY not found in environment variables.")
    print("Please check your .env file (is it named correctly? is it in the 'backend' folder?).")
    exit()

print("✅ API Key found in environment.")
# To be safe, let's not print the actual key. We'll just show the first few chars.
print(f"   Key starts with: {api_key[:7]}...")

# 2. Try to connect to the Groq API and make a simple request
try:
    print("\nAttempting to connect to Groq client...")
    client = Groq(api_key=api_key)
    
    print("Client initialized. Sending a test message...")
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "Say this is a test.",
            }
        ],
        model="llama3-8b-8192",
    )
    
    response = chat_completion.choices[0].message.content
    print("\n✅ SUCCESS! Groq API responded:")
    print(f'   "{response}"')

except GroqError as e:
    print("\n❌ ERROR: An API error occurred.")
    print(f"   Error Type: {type(e).__name__}")
    print(f"   Error Message: {e}")
    if "authentication" in str(e).lower():
        print("\n   This is likely an Authentication Error. Your API key itself is probably invalid or copied incorrectly.")
        print("   Please go back to the Groq Console, create a new key, and paste it into your .env file.")

except Exception as e:
    print(f"\n❌ ERROR: A general error occurred: {e}")