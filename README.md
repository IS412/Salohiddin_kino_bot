# Telegram Movie Bot

A Telegram bot that allows users to retrieve movies by codes, with forced subscription and admin features.

## Features

- **Forced Subscription**: Users must join a specific channel to use the bot.
- **File ID System**: Admins can upload videos/files, which are stored with unique codes.
- **Search/Retrieval**: Users can send codes to get the corresponding files.
- **Admin Panel**: Broadcast messages and view statistics.
- **Deep Linking**: Support for links like `t.me/yourbot?start=movie123`.

## Setup

1. **Get Bot Token**:
   - Go to [@BotFather](https://t.me/botfather) on Telegram.
   - Create a new bot and get the token.

2. **Get Channel ID**:
   - Add your bot as admin to the channel.
   - Send a message in the channel.
   - Use `https://api.telegram.org/bot<YourBOTToken>/getUpdates` to find the channel ID (it will be negative for channels).

3. **Get Your User ID**:
   - Message [@userinfobot](https://t.me/userinfobot) to get your Telegram user ID.

4. **Edit `main.py`**:
   - Replace `YOUR_BOT_TOKEN` with your bot token.
   - Replace `CHANNEL_ID` with your channel username (e.g., '@YourChannel') or ID.
   - Replace `ADMIN_ID` with your user ID.

5. **Install Dependencies**:
   - Run `pip install -r requirements.txt`

6. **Run the Bot**:
   - Run `python main.py`

## Usage

- **For Users**:
  - Start the bot with `/start`.
  - If not joined the channel, click the join button.
  - Send a movie code to receive the file.
  - Or use deep links: `t.me/yourbot?start=movie123`

- **For Admins**:
  - Send video or document files to the bot to save them with a code.
  - Use `/admin` to see commands.
  - Use `/broadcast <message>` to send messages to all joined users.
  - Use `/stats` to see user and file statistics.

## Database

The bot uses SQLite (`bot.db`) with two tables:
- `users`: Stores user IDs and join status.
- `files`: Stores codes, file IDs, and types.