@echo off
echo ========================================
echo    GITHUB PUSH HELPER
echo ========================================
echo.

echo [1] Make sure your repository exists at:
echo     https://github.com/Sanjai-Quest/Hr_policy_chatbot
echo.

echo [2] If it doesn't exist, create it now:
echo     - Go to: https://github.com/new
echo     - Name: Hr_policy_chatbot
echo     - Make it Public
echo     - Don't initialize with README
echo.

echo [3] Get a new Personal Access Token:
echo     - Go to: https://github.com/settings/tokens
echo     - Generate new token (classic)
echo     - Select: repo, workflow
echo     - Copy the token
echo.

echo [4] Replace YOUR_NEW_TOKEN below and run:
echo.
echo git push https://Sanjai-Quest:YOUR_NEW_TOKEN@github.com/Sanjai-Quest/Hr_policy_chatbot.git main
echo.

pause
