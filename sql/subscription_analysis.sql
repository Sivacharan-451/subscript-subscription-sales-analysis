
-- ============================================================
-- COMPANY SUBSCRIPTION SALES ANALYSIS
-- Phase 4: MySQL SQL Analysis
-- Database: MySQL 8.0+
-- ============================================================


-- ============================================================
-- SECTION 1: DATABASE SETUP
-- ============================================================

CREATE DATABASE IF NOT EXISTS subscription_sales_db;

USE subscription_sales_db;


-- ============================================================
-- SECTION 2: CREATE TABLE
-- Run this before importing the cleaned CSV file.
-- ============================================================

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


-- ============================================================
-- SECTION 3: DATA VALIDATION
-- Run these queries after importing the cleaned CSV.
-- ============================================================

-- 3.1 Total records

SELECT COUNT(*) AS total_subscriptions
FROM subscriptions;


-- 3.2 Total unique customers

SELECT COUNT(DISTINCT Customer_ID) AS total_customers
FROM subscriptions;


-- 3.3 Check duplicate subscription IDs

SELECT
    Subscription_ID,
    COUNT(*) AS duplicate_count
FROM subscriptions
GROUP BY Subscription_ID
HAVING COUNT(*) > 1;


-- 3.4 Check missing values

SELECT
    SUM(Subscription_ID IS NULL) AS missing_subscription_id,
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


-- 3.5 Check subscription status values

SELECT DISTINCT Subscription_Status
FROM subscriptions;


-- 3.6 Check plan values

SELECT DISTINCT Plan
FROM subscriptions;


-- 3.7 Check billing cycle values

SELECT DISTINCT Billing_Cycle
FROM subscriptions;


-- 3.8 Check invalid prices

SELECT *
FROM subscriptions
WHERE Monthly_Price <= 0
   OR Contract_Amount <= 0;


-- 3.9 Check invalid dates

SELECT *
FROM subscriptions
WHERE Subscription_End_Date < Subscription_Start_Date;


-- 3.10 Preview records

SELECT *
FROM subscriptions
LIMIT 10;


-- ============================================================
-- SECTION 4: OVERALL BUSINESS KPIs
-- ============================================================

-- 4.1 Total subscriptions and customers

SELECT
    COUNT(*) AS total_subscriptions,
    COUNT(DISTINCT Customer_ID) AS total_customers
FROM subscriptions;


-- 4.2 Subscription status summary

SELECT
    Subscription_Status,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Subscription_Status
ORDER BY subscription_count DESC;


-- 4.3 Total and average contract value

SELECT
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions;


-- 4.4 Overall subscription summary

SELECT
    COUNT(*) AS total_subscriptions,
    COUNT(DISTINCT Customer_ID) AS total_customers,

    SUM(Subscription_Status = 'Active') AS active_subscriptions,

    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,

    SUM(Subscription_Status = 'Expired') AS expired_subscriptions,

    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,

    ROUND(AVG(Contract_Amount), 2) AS average_contract_value

FROM subscriptions;


-- ============================================================
-- SECTION 5: PLAN ANALYSIS
-- ============================================================

-- 5.1 Subscription count by plan

SELECT
    Plan,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Plan
ORDER BY subscription_count DESC;


-- 5.2 Revenue/contract value by plan

SELECT
    Plan,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Plan
ORDER BY total_contract_value DESC;


-- 5.3 Plan-wise subscription status

SELECT
    Plan,
    Subscription_Status,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Plan, Subscription_Status
ORDER BY Plan, subscription_count DESC;


-- 5.4 Active subscriptions by plan

SELECT
    Plan,
    COUNT(*) AS active_subscriptions,
    ROUND(SUM(Contract_Amount), 2) AS active_contract_value
FROM subscriptions
WHERE Subscription_Status = 'Active'
GROUP BY Plan
ORDER BY active_subscriptions DESC;


-- ============================================================
-- SECTION 6: MONTHLY SUBSCRIPTION ANALYSIS
-- ============================================================

-- 6.1 Monthly new subscriptions

SELECT
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m') AS subscription_month,
    COUNT(*) AS new_subscriptions,
    COUNT(DISTINCT Customer_ID) AS new_customers
FROM subscriptions
GROUP BY DATE_FORMAT(Subscription_Start_Date, '%Y-%m')
ORDER BY subscription_month;


-- 6.2 Monthly contract value of newly started subscriptions

SELECT
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m') AS subscription_month,
    COUNT(*) AS new_subscriptions,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY DATE_FORMAT(Subscription_Start_Date, '%Y-%m')
ORDER BY subscription_month;


-- 6.3 Monthly subscription count by plan

SELECT
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m') AS subscription_month,
    Plan,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY
    DATE_FORMAT(Subscription_Start_Date, '%Y-%m'),
    Plan
ORDER BY subscription_month, Plan;


-- ============================================================
-- SECTION 7: SUBSCRIPTION STATUS ANALYSIS
-- ============================================================

-- 7.1 Status distribution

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


-- 7.2 Cancelled subscription percentage
-- This is the percentage of records marked Cancelled,
-- NOT a true monthly churn rate.

SELECT
    COUNT(*) AS total_subscriptions,

    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,

    ROUND(
        SUM(Subscription_Status = 'Cancelled') * 100.0
        / COUNT(*),
        2
    ) AS cancelled_record_percentage

FROM subscriptions;


-- 7.3 Cancellation percentage by plan

SELECT
    Plan,
    COUNT(*) AS total_subscriptions,

    SUM(Subscription_Status = 'Cancelled') AS cancelled_subscriptions,

    ROUND(
        SUM(Subscription_Status = 'Cancelled') * 100.0
        / COUNT(*),
        2
    ) AS cancelled_percentage

FROM subscriptions
GROUP BY Plan
ORDER BY cancelled_percentage DESC;


-- ============================================================
-- SECTION 8: REGION ANALYSIS
-- ============================================================

-- 8.1 Subscription count by region

SELECT
    Region,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Region
ORDER BY subscription_count DESC;


-- 8.2 Contract value by region

SELECT
    Region,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Region
ORDER BY total_contract_value DESC;


-- 8.3 Subscription status by region

SELECT
    Region,
    Subscription_Status,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Region, Subscription_Status
ORDER BY Region, subscription_count DESC;


-- 8.4 Plan performance by region

SELECT
    Region,
    Plan,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY Region, Plan
ORDER BY Region, contract_value DESC;


-- ============================================================
-- SECTION 9: BILLING CYCLE ANALYSIS
-- ============================================================

-- 9.1 Subscription count by billing cycle

SELECT
    Billing_Cycle,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Billing_Cycle
ORDER BY subscription_count DESC;


-- 9.2 Contract value by billing cycle

SELECT
    Billing_Cycle,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Billing_Cycle
ORDER BY total_contract_value DESC;


-- 9.3 Billing cycle by plan

SELECT
    Plan,
    Billing_Cycle,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY Plan, Billing_Cycle
ORDER BY Plan, subscription_count DESC;


-- ============================================================
-- SECTION 10: SALES CHANNEL ANALYSIS
-- ============================================================

-- 10.1 Subscription count by sales channel

SELECT
    Sales_Channel,
    COUNT(*) AS subscription_count,
    COUNT(DISTINCT Customer_ID) AS customer_count
FROM subscriptions
GROUP BY Sales_Channel
ORDER BY subscription_count DESC;


-- 10.2 Contract value by sales channel

SELECT
    Sales_Channel,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value,
    ROUND(AVG(Contract_Amount), 2) AS average_contract_value
FROM subscriptions
GROUP BY Sales_Channel
ORDER BY total_contract_value DESC;


-- 10.3 Sales channel by plan

SELECT
    Sales_Channel,
    Plan,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS contract_value
FROM subscriptions
GROUP BY Sales_Channel, Plan
ORDER BY Sales_Channel, contract_value DESC;


-- ============================================================
-- SECTION 11: RENEWAL ANALYSIS
-- IMPORTANT: Renewal_Count in this synthetic dataset is random.
-- Use these queries only to practice SQL, not as real business
-- evidence about renewal behavior.
-- ============================================================

-- 11.1 Average renewal count by plan

SELECT
    Plan,
    ROUND(AVG(Renewal_Count), 2) AS average_renewal_count,
    MAX(Renewal_Count) AS maximum_renewal_count
FROM subscriptions
GROUP BY Plan
ORDER BY average_renewal_count DESC;


-- 11.2 Renewal count distribution

SELECT
    Renewal_Count,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Renewal_Count
ORDER BY Renewal_Count;


-- 11.3 Renewal count by billing cycle

SELECT
    Billing_Cycle,
    ROUND(AVG(Renewal_Count), 2) AS average_renewal_count
FROM subscriptions
GROUP BY Billing_Cycle
ORDER BY average_renewal_count DESC;


-- ============================================================
-- SECTION 12: CUSTOMER ANALYSIS
-- ============================================================

-- 12.1 Top 10 customers by total contract value

SELECT
    Customer_ID,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value
FROM subscriptions
GROUP BY Customer_ID
ORDER BY total_contract_value DESC
LIMIT 10;


-- 12.2 Customers with multiple subscriptions

SELECT
    Customer_ID,
    COUNT(*) AS subscription_count
FROM subscriptions
GROUP BY Customer_ID
HAVING COUNT(*) > 1
ORDER BY subscription_count DESC;


-- 12.3 Customer-level contract value

SELECT
    Customer_ID,
    COUNT(*) AS subscription_count,
    ROUND(SUM(Contract_Amount), 2) AS total_contract_value
FROM subscriptions
GROUP BY Customer_ID
ORDER BY total_contract_value DESC;


-- ============================================================
-- SECTION 13: ACTIVE SUBSCRIPTION MRR AND ARR
-- Snapshot-based estimates using active subscriptions.
-- ============================================================

-- 13.1 Monthly Recurring Revenue (MRR) estimate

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


-- 13.2 Annual Recurring Revenue (ARR) estimate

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


-- 13.3 MRR by plan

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


-- 13.4 MRR by region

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


-- ============================================================
-- SECTION 14: FINAL SUMMARY REPORT
-- ============================================================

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


