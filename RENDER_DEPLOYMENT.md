# Render Deployment Guide

This guide will help you deploy your Flask application to Render using PostgreSQL.

## Prerequisites

1. A GitHub account with your code repository
2. A Render account (sign up at https://render.com)

## Step 1: Create a PostgreSQL Database on Render

1. Log in to your Render dashboard
2. Click **"New +"** and select **"PostgreSQL"**
3. Configure your database:
   - **Name**: Choose a name (e.g., `ventixe-events-db`)
   - **Database**: Leave default or choose a name (e.g., `ventixe_events`)
   - **User**: Leave default or choose a username
   - **Region**: Select the region closest to your users
   - **PostgreSQL Version**: Use the latest stable version
   - **Plan**: Choose a plan (Free tier available for testing)
4. Click **"Create Database"**
5. Wait for the database to be provisioned (usually takes 1-2 minutes)

## Step 2: Get Database Connection Details

Once your database is created:

1. Go to your PostgreSQL database dashboard on Render
2. Find the **"Connections"** section
3. You'll see the following connection details:
   - **Host**: `dpg-xxxxx-a.oregon-postgres.render.com` (example)
   - **Port**: `5432`
   - **Database**: Your database name
   - **User**: Your database user
   - **Password**: Click "Show" to reveal the password (save this securely!)

## Step 3: Deploy Your Web Service

1. In your Render dashboard, click **"New +"** and select **"Web Service"**
2. Connect your GitHub repository:
   - Click **"Connect GitHub"** if not already connected
   - Authorize Render to access your repositories
   - Select the repository containing your Flask app
3. Configure your web service:
   - **Name**: Choose a name (e.g., `ventixe-events-app`)
   - **Region**: Select the same region as your database
   - **Branch**: `main` (or your default branch)
   - **Root Directory**: Leave empty (or specify if your app is in a subdirectory)
   - **Runtime**: `Python 3`
   - **Build Command**: 
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**: 
     ```bash
     gunicorn wsgi:application
     ```
4. Click **"Advanced"** to configure environment variables

## Step 4: Set Environment Variables

In the **"Environment"** section of your web service settings, add the following variables:

### Required Database Variables

```
DB_HOST=<your-postgres-host>
DB_USER=<your-postgres-user>
DB_PASS=<your-postgres-password>
DB_NAME=<your-database-name>
```

**Example:**
```
DB_HOST=dpg-xxxxx-a.oregon-postgres.render.com
DB_USER=ventixe_user
DB_PASS=your_secure_password_here
DB_NAME=ventixe_events
```

### Other Required Variables

```
SECRET_KEY=<generate-a-random-secret-key>
VENTIXE_SECRET_KEY=<same-as-secret-key-or-different>
VENTIXE_COOKIE_SECURE=1
```

### MongoDB Variables (if using MongoDB)

```
MONGODB_URI=<your-mongodb-connection-string>
MONGODB_DATABASE=ventixe_events
```

### Optional Variables

```
FLASK_ENV=production
PYTHON_VERSION=3.11
```

## Step 5: Generate a Secret Key

Generate a secure secret key for your application:

**Using Python:**
```python
import secrets
print(secrets.token_hex(32))
```

**Using OpenSSL:**
```bash
openssl rand -hex 32
```

Copy the generated key and use it for both `SECRET_KEY` and `VENTIXE_SECRET_KEY`.

## Step 6: Install Gunicorn

Make sure `gunicorn` is in your `requirements.txt`. If not, add it:

```txt
gunicorn
```

## Step 7: Deploy

1. Click **"Create Web Service"**
2. Render will start building and deploying your application
3. Monitor the build logs for any errors
4. Once deployed, your app will be available at `https://your-app-name.onrender.com`

## Step 8: Test the Deployment

1. Visit your app URL: `https://your-app-name.onrender.com`
2. Test the database connection: `https://your-app-name.onrender.com/db-test`
   - You should see: "Database connection successful!"

## Troubleshooting

### Database Connection Issues

If you see connection errors:

1. **Verify environment variables** are set correctly in Render dashboard
2. **Check database status** - ensure it's running and not paused
3. **Verify connection details** - host, user, password, and database name
4. **Check firewall rules** - Render databases are accessible from Render services by default

### Build Failures

1. **Check build logs** in Render dashboard
2. **Verify requirements.txt** includes all dependencies
3. **Check Python version** - ensure compatibility with your code
4. **Verify file paths** - ensure all files are in the correct locations

### Application Errors

1. **Check runtime logs** in Render dashboard
2. **Verify all environment variables** are set
3. **Test database connection** using `/db-test` route
4. **Check application logs** for specific error messages

## Database Migration Notes

### Important Changes from MySQL to PostgreSQL

1. **Connection**: Now uses `psycopg2` instead of `pymysql`
2. **Cursor**: Uses `RealDictCursor` for dictionary-like row access
3. **Placeholders**: Both use `%s`, so SQL queries remain compatible
4. **Auto-increment**: PostgreSQL uses `SERIAL` or `BIGSERIAL` instead of `AUTO_INCREMENT`
5. **Last Insert ID**: Uses `RETURNING id` clause instead of `cursor.lastrowid`

### If You Need to Migrate Existing Data

1. Export data from MySQL
2. Transform data format if needed
3. Import into PostgreSQL
4. Update any schema differences (data types, constraints, etc.)

## Render-Specific Features

### Auto-Deploy

Render automatically deploys when you push to your connected branch. To disable:
- Go to your service settings
- Toggle "Auto-Deploy" off

### Custom Domains

1. Go to your service settings
2. Click "Custom Domains"
3. Add your domain and follow DNS configuration instructions

### Environment Groups

For managing multiple services with shared environment variables:
1. Create an Environment Group
2. Add variables to the group
3. Link services to the group

## Cost Considerations

- **Free Tier**: Includes 750 hours/month of web service runtime and a free PostgreSQL database
- **Paid Plans**: Start at $7/month for web services and $7/month for databases
- **Sleep Mode**: Free tier services sleep after 15 minutes of inactivity (wakes on first request)

## Security Best Practices

1. **Never commit secrets** to your repository
2. **Use environment variables** for all sensitive data
3. **Enable HTTPS** (automatic on Render)
4. **Set VENTIXE_COOKIE_SECURE=1** for production
5. **Use strong SECRET_KEY** values
6. **Regularly rotate passwords** and keys

## Support

- Render Documentation: https://render.com/docs
- Render Community: https://community.render.com
- Render Status: https://status.render.com

