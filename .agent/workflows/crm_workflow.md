---
description: How to run, test, and manage the Premium CRM Application
---

# Premium CRM Workflow

This workflow guides you through the standard operations of the Premium CRM system.

## 1. Setup and Initialization
Before running the app for the first time or to reset the data.

// turbo
1. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

// turbo
2. Seed the database with demo data:
   ```bash
   python seed_data.py
   ```

## 2. Running the Application
// turbo
1. Start the Flask development server:
   ```bash
   python run.py
   ```
2. Open your browser and navigate to `http://127.0.0.1:5000`.

## 3. Standard Sales Workflow
Follow these steps to track a potential customer from start to finish:

1. **Add Customer:** Go to the `Customers` tab and click `+ Add Customer`.
2. **Create Lead:** In the `Leads` tab, create a new lead and link it to the customer.
3. **Move Pipeline:** Update the Lead status (New -> Contacted -> Interested).
4. **Convert to Deal:** Once interested, create a `Deal` in the Deals tab with a specific value.
5. **Win Deal:** Move the deal stage to `Closed Won` to see the revenue reflect on the Dashboard.

## 4. Support Workflow
1. **Open Ticket:** When a customer has an issue, go to the `Support` tab and click `+ New Ticket`.
2. **Assign & Track:** View the ticket on the Dashboard or Support list.
3. **Resolve:** Update the status to `Resolved` once fixed.

## 5. Data Management
1. **Export Data:** Navigate to `Customers` and click the `Export to Excel` button to download a professional report.
2. **Add Notes:** Open a `Customer Profile` to add manual interaction notes to their timeline.
3. **Manage Users:** (Admins Only) Use the `Users` tab to create or remove team accounts.
