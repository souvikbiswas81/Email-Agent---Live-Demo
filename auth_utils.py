"""
Utility script to help generate the initial long-lived refresh token.

Instructions:
1. Go to Google OAuth 2.0 Playground: https://developers.google.com/oauthplayground/
2. Click the gear icon (Settings) in the top right.
3. Check "Use your own OAuth credentials".
4. Enter your GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.
5. In Step 1 on the left panel, input your own scopes at the bottom:
   https://www.googleapis.com/auth/gmail.modify,https://www.googleapis.com/auth/drive.readonly
6. Click "Authorize APIs" and sign in with the Google Account you want to use.
7. Click "Continue" despite any warnings (if your app is in testing).
8. In Step 2, click "Exchange authorization code for tokens".
9. Copy the generated "Refresh token" and add it to your .env file as GOOGLE_REFRESH_TOKEN.
"""

if __name__ == "__main__":
    print("Please read the instructions in this file (auth_utils.py) to generate your refresh token using the Google OAuth 2.0 Playground.")
