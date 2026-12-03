
-- Company Subscription Sales Analysis
-- MySQL 8.0+

CREATE DATABASE IF NOT EXISTS subscription_sales_db;

USE subscription_sales_db;


-- Create subscriptions table

CREATE TABLE IF NOT EXISTS subscriptions (
    Subscription_ID VARCHAR(20) PRIMARY KEY,
    Customer_ID VARCHAR(20),
    Subscription_Start_Date DATE,
    Subscription_End_Date DATE,
    Plan VARCHAR(20),
    Billing_Cycle VARCHAR(20),
    Subscription_Status VARCHAR(20),
    Monthly_Price DECIMAL(10,2),
    Contract_Amount DECIMAL(10,2),
    Region VARCHAR(30),
    Sales_Channel VARCHAR(30),
    Renewal_Count INT
);


-- 1. Data validation

SELECT COUNT(*) AS total_subscriptions
FROM subscriptions;

SELECT COUNT(DISTINCT Customer_ID) AS total_customers
FROM subscriptions;

-- Check duplicate IDs before importing into the main table.
-- The primary key prevents duplicates in subscriptions.

SELECT
    Subscription_ID,
    COUNT(*) AS duplicate_count
FROM subscriptions
GROUP BY Subscription_ID
HAVING COUNT(*) > 1;

-- Check missing values

SELECT
    SUM(Customer_ID IS NULL) AS missing_customer_id,
    SUM(Subscription_Start_Date IS NULL) AS missing_start_date,
    SUM(Plan IS NULL) AS missing_plan,
    SUM(Billing_Cycle IS NULL) AS missing_billing_cycle,
    SUM(Subscription_Status IS NULL) AS missing_status,
    SUM(Monthly_Price IS NULL) AS missing_monthly_price,
    SUM(Contract_Amount IS NULL) AS missing_contract_amount,
    SUM(Region IS NULL) AS missing_region,
    SUM(Sales_Channel IS NULL) AS missing_sales_channel
FROM subscriptions;

-- Check available subscription statuses

SELECT DISTINCT Subscription_Status
FROM subscriptions;

SELECT DISTINCT Plan
FROM subscriptions;

SELECT DISTINCT Billing_Cycle
FROM subscriptions;

-- Check invalid prices

SELECT *
FROM subscriptions
WHERE Monthly_Price <= 0
   OR Contract_Amount <= 0;

-- Check invalid subscription dates

SELECT *
FROM subscriptions
WHERE Subscription_End_Date < Subscription_Start_Date;

-- View sample records

SELECT *
FROM subscriptions
LIMIT 10;


-- 2. Overall business KPIs

SELECT
    COUNT(*) AS total_subscriptions,
    COUNT(DISTINCT Customer_ID) AS total_customers
FROM subscriptions;

-- Subscription status summary

SELECT
    Subscription_Status,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Subscription_Status
ORDER BY subscription_count DESC;

-- Contract value summary

SELECT
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions;

-- Overall business summary

SELECT
    COUNT(*) AS total_subscriptions,
    COUNT(DISTINCT Customer_ID) AS total_customers,
    SUM(Subscription_Status = 'Active') AS active_subscriptions,
    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,
    SUM(Subscription_Status = 'Expired') AS expired_subscriptions,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions;


-- 3. Subscription plan analysis

-- Subscription count by plan

SELECT
    Plan,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Plan
ORDER BY subscription_count DESC;

-- Contract value by plan

SELECT
    Plan,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Plan
ORDER BY total_contract_value DESC;

-- Plan-wise subscription status

SELECT
    Plan,
    Subscription_Status,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Plan, Subscription_Status
ORDER BY Plan, subscription_count DESC;

-- Active subscriptions by plan

SELECT
    Plan,
    COUNT(*) AS active_subscriptions,
    ROUND(SUM(Contract_Amount), 2) AS active_contract_value
FROM subscriptions
WHERE Subscription_Status = 'Active'
GROUP BY Plan
ORDER BY active_subscriptions DESC;


-- 4. Monthly subscription analysis

-- New subscriptions by month

SELECT
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m') AS subscription_month,
    COUNT(*) AS new_subscriptions,
    COUNT(DISTINCT Customer_ID) AS new_customers
FROM subscriptions
GROUP BY DATE_FORMAT(Subscription_Start_Date, '%Y-%m')
ORDER BY subscription_month;

-- Monthly contract value

SELECT
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m') AS subscription_month,
    COUNT(*) AS new_subscriptions,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY DATE_FORMAT(Subscription_Start_Date, '%Y-%m')
ORDER BY subscription_month;

-- Monthly subscriptions by plan

SELECT
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m') AS subscription_month,
    Plan,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m'),
    Plan
ORDER BY subscription_month, Plan;


-- 5. Subscription status analysis

-- Status distribution

SELECT
    Subscription_Status,
    COUNT(*) AS subscription_count,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM subscriptions),
        2
    ) AS percentage
FROM subscriptions
GROUP BY Subscription_Status
ORDER BY subscription_count DESC;

-- Overall cancellation percentage

SELECT
    COUNT(*) AS total_subscriptions,
    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,
    ROUND(
        SUM(Subscription_Status = 'Cancelled') * 100.0 / COUNT(*),
        2
    ) AS cancelled_record_percentage
FROM subscriptions;

-- Cancellation percentage by plan

SELECT
    Plan,
    COUNT(*) AS total_subscriptions,
    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,
    ROUND(
        SUM(Subscription_Status = 'Cancelled') * 100.0 / COUNT(*),
        2
    ) AS cancelled_percentage
FROM subscriptions
GROUP BY Plan
ORDER BY cancelled_percentage DESC;


-- 6. Region analysis

-- Subscription count by region

SELECT
    Region,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Region
ORDER BY subscription_count DESC;

-- Contract value by region

SELECT
    Region,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Region
ORDER BY total_contract_value DESC;

-- Subscription status by region

SELECT
    Region,
    Subscription_Status,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Region, Subscription_Status
ORDER BY Region, subscription_count DESC;

-- Plan performance by region

SELECT
    Region,
    Plan,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY Region, Plan
ORDER BY Region, contract_value DESC;


-- 7. Billing cycle analysis

-- Subscription count by billing cycle

SELECT
    Billing_Cycle,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Billing_Cycle
ORDER BY subscription_count DESC;

-- Contract value by billing cycle

SELECT
    Billing_Cycle,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Billing_Cycle
ORDER BY total_contract_value DESC;

-- Billing cycle by plan

SELECT
    Plan,
    Billing_Cycle,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY Plan, Billing_Cycle
ORDER BY Plan, subscription_count DESC;


-- 8. Sales channel analysis

-- Subscription count by sales channel

SELECT
    Sales_Channel,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Sales_Channel
ORDER BY subscription_count DESC;

-- Contract value by sales channel

SELECT
    Sales_Channel,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Sales_Channel
ORDER BY total_contract_value DESC;

-- Sales channel performance by plan

SELECT
    Sales_Channel,
    Plan,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY Sales_Channel, Plan
ORDER BY Sales_Channel, contract_value DESC;


-- 9. Renewal analysis
-- Renewal_Count is randomly generated in this dataset.

-- Average renewals by plan

SELECT
    Plan,
    ROUND(AVG(Renewal_Count), 2) AS average_renewal_count,
    MAX(Renewal_Count) AS maximum_renewal_count
FROM subscriptions
GROUP BY Plan
ORDER BY average_renewal_count DESC;

-- Renewal count distribution

SELECT
    Renewal_Count,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Renewal_Count
ORDER BY Renewal_Count;

-- Renewals by billing cycle

SELECT
    Billing_Cycle,
    ROUND(AVG(Renewal_Count), 2) AS average_renewal_count
FROM subscriptions
GROUP BY Billing_Cycle
ORDER BY average_renewal_count DESC;


-- 10. Customer analysis

-- Top 10 customers by contract value

SELECT
    Customer_ID,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value
FROM subscriptions
GROUP BY Customer_ID
ORDER BY total_contract_value DESC
LIMIT 10;

-- Customers with multiple subscriptions

SELECT
    Customer_ID,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Customer_ID
HAVING COUNT(*) > 1
ORDER BY subscription_count DESC;

-- Customer-wise contract value

SELECT
    Customer_ID,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value
FROM subscriptions
GROUP BY Customer_ID
ORDER BY total_contract_value DESC;


-- 11. MRR and ARR analysis
-- Calculations are based on active subscriptions.

-- Monthly Recurring Revenue (MRR)

SELECT
    ROUND(
        SUM(
            CASE
                WHEN Billing_Cycle = 'Monthly'
                    THEN Monthly_Price
                WHEN Billing_Cycle = 'Annual'
                    THEN Contract_Amount / 12
                ELSE 0
            END
        ),
        2
    ) AS estimated_mrr
FROM subscriptions
WHERE Subscription_Status = 'Active';

-- Annual Recurring Revenue (ARR)

SELECT
    ROUND(
        SUM(
            CASE
                WHEN Billing_Cycle = 'Monthly'
                    THEN Monthly_Price * 12
                WHEN Billing_Cycle = 'Annual'
                    THEN Contract_Amount
                ELSE 0
            END
        ),
        2
    ) AS estimated_arr
FROM subscriptions
WHERE Subscription_Status = 'Active';

-- MRR by plan

SELECT
    Plan,
    ROUND(
        SUM(
            CASE
                WHEN Billing_Cycle = 'Monthly'
                    THEN Monthly_Price
                WHEN Billing_Cycle = 'Annual'
                    THEN Contract_Amount / 12
                ELSE 0
            END
        ),
        2
    ) AS estimated_mrr
FROM subscriptions
WHERE Subscription_Status = 'Active'
GROUP BY Plan
ORDER BY estimated_mrr DESC;

-- MRR by region

SELECT
    Region,
    ROUND(
        SUM(
            CASE
                WHEN Billing_Cycle = 'Monthly'
                    THEN Monthly_Price
                WHEN Billing_Cycle = 'Annual'
                    THEN Contract_Amount / 12
                ELSE 0
            END
        ),
        2
    ) AS estimated_mrr
FROM subscriptions
WHERE Subscription_Status = 'Active'
GROUP BY Region
ORDER BY estimated_mrr DESC;


-- 12. Final business summary

SELECT
    COUNT(*) AS total_subscriptions,
    COUNT(DISTINCT Customer_ID) AS total_customers,

    SUM(Subscription_Status = 'Active') AS active_subscriptions,
    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,
    SUM(Subscription_Status = 'Expired') AS expired_subscriptions,

    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value,

    ROUND(
        SUM(
            CASE
                WHEN Subscription_Status = 'Active'
                     AND Billing_Cycle = 'Monthly'
                    THEN Monthly_Price

                WHEN Subscription_Status = 'Active'
                     AND Billing_Cycle = 'Annual'
                    THEN Contract_Amount / 12

                ELSE 0
            END
        ),
        2
    ) AS estimated_mrr

FROM subscriptions;
