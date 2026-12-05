# Database Management Guide

## ✅ Your Data is Now Safe!

Your users and data will **persist** between runs. The database has been updated to protect your data.

---

## How to Use the Database

### 🚀 First Run (Fresh Installation)

```bash
python seed_data.py
```

This will:
- Create the database tables
- Add 3 sample users:
  - `admin@crm.com` / `admin123` (Admin role)
  - `sarah@crm.com` / `sales123` (Sales role)
  - `steve@crm.com` / `support123` (Support role)
- Add sample customers, leads, deals, and tickets

### 🔄 Subsequent Runs

```bash
python run.py
```

✅ **Your data is preserved!** When you run the app again, all users and data you created will still be there.

---

## 🧹 Reset the Database (Optional)

If you want to clear all data and start fresh:

```bash
python seed_data.py --reset
```

**Warning:** This will delete all users, customers, deals, and other data. Use only when you want a clean slate.

---

## 📊 Database Features

- **SQLite Database**: Data is stored in `crm.db` file
- **Automatic Table Creation**: Tables are created automatically when needed
- **Data Persistence**: All data is saved between sessions
- **Sample Data**: Default seed data includes realistic examples

---

## 🆘 Troubleshooting

### Problem: Users/Data Keep Disappearing
- ✅ **Fixed!** Make sure you're using the updated `seed_data.py`
- Only run `seed_data.py` once (on first setup)
- Run `run.py` for normal operation

### Problem: Want to See Sample Data Again
- Run: `python seed_data.py --reset`
- Then run: `python run.py`

### Problem: Database Error
- Delete the `crm.db` file and run `python seed_data.py` again

---

## 📝 Best Practices

1. **Keep `seed_data.py` for initial setup only** - Don't run it repeatedly
2. **Use `run.py` to start the app normally** - Your data will be preserved
3. **Backup your `crm.db` file regularly** if you have important data
4. **Run with `--reset` when you want a fresh start** - This is safer than manual deletion

---

Enjoy your CRM! 🎉 Your data is now safe and persistent.
