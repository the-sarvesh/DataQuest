# Oracle Autonomous Database Setup

Dataquest connects to Oracle Autonomous Database through local environment variables and an Oracle wallet. The project never needs access to the OCI console itself.

## Step 1: Download Wallet

In OCI:

1. Open your Autonomous Database.
2. Click **Database connection**.
3. Download the instance wallet.
4. Unzip it locally into:

```text
C:\Users\91637\OneDrive\Documents\DataQuest\.secrets\oracle_wallet
```

Do not commit this folder.

## Step 2: Create Local `.env`

Create a root `.env` file:

```env
APP_NAME=Dataquest
APP_ENV=local

ORACLE_USER=DATAQUEST_APP
ORACLE_PASSWORD=replace_me
ORACLE_DSN=replace_me_low
ORACLE_CONFIG_DIR=C:\Users\91637\OneDrive\Documents\DataQuest\.secrets\oracle_wallet
ORACLE_WALLET_LOCATION=C:\Users\91637\OneDrive\Documents\DataQuest\.secrets\oracle_wallet
ORACLE_WALLET_PASSWORD=replace_me

LLM_PROVIDER=openai
OPENAI_API_KEY=replace_me
OPENAI_FAST_MODEL=gpt-4.1-mini
OPENAI_STRONG_MODEL=gpt-4.1
```

Never paste passwords or wallet contents into chat.

## Step 3: Recommended Oracle Users

For setup/admin actions, use a user that can create tables. For runtime, prefer a narrower read-only user.

Example setup user:

```sql
CREATE USER DATAQUEST_APP IDENTIFIED BY "replace_with_strong_password";
GRANT CREATE SESSION TO DATAQUEST_APP;
GRANT CREATE TABLE TO DATAQUEST_APP;
GRANT CREATE VIEW TO DATAQUEST_APP;
GRANT CREATE SEQUENCE TO DATAQUEST_APP;
```

Example read-only user:

```sql
CREATE USER DATAQUEST_READONLY IDENTIFIED BY "replace_with_strong_password";
GRANT CREATE SESSION TO DATAQUEST_READONLY;
```

Grant only selected tables to the read-only user after tables exist.

## Access Modes

Dataquest will support two modes:

- Service-user mode: the backend connects using configured credentials. This is best for reliable hackathon demos.
- User DB login mode: users enter DB credentials for a temporary session, closer to the Data Guru video. Passwords are not stored.

