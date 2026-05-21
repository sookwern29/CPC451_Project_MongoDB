// ============================================================
// queries.js  –  Mongosh versions of all 4 analytical queries
// ============================================================
// Usage (standalone, port 27017):
//   mongosh "mongodb://localhost:27017/ecommerce_db" queries.js
//
// Usage (docker, port 27018):
//   mongosh "mongodb://localhost:27018/ecommerce_db" queries.js
// ============================================================

use("ecommerce_db");

// ────────────────────────────────────────────────────────────
// Q1: Top Revenue Product Categories
//     Top 10 category/sub-category by total revenue,
//     enriched with profit margin, discount, and unit price
// ────────────────────────────────────────────────────────────
print("\n=== Q1: Top Revenue Product Categories ===");
db.orders.aggregate([
  {
    $group: {
      _id:               { category: "$category", sub_category: "$sub_category" },
      total_revenue:     { $sum:  "$total_price_usd" },
      total_profit:      { $sum:  "$profit_usd" },
      total_orders:      { $sum:  1 },
      avg_profit_margin: { $avg:  "$profit_margin_percent" },
      avg_discount:      { $avg:  "$discount_percent" },
      avg_unit_price:    { $avg:  "$unit_price_usd" }
    }
  },
  { $sort:  { total_revenue: -1 } },
  { $limit: 10 },
  {
    $project: {
      category:          "$_id.category",
      sub_category:      "$_id.sub_category",
      total_revenue:     { $round: ["$total_revenue",     2] },
      total_profit:      { $round: ["$total_profit",      2] },
      total_orders:      1,
      avg_profit_margin: { $round: ["$avg_profit_margin", 2] },
      avg_discount:      { $round: ["$avg_discount",      2] },
      avg_unit_price:    { $round: ["$avg_unit_price",    2] },
      _id: 0
    }
  }
]).forEach(printjson);


// ────────────────────────────────────────────────────────────
// Q2: Most Profitable Countries
//     Top 10 countries by total profit with revenue,
//     profit margin, order count and avg order value
// ────────────────────────────────────────────────────────────
print("\n=== Q2: Most Profitable Countries ===");
db.orders.aggregate([
  {
    $group: {
      _id:               "$country",
      total_profit:      { $sum:  "$profit_usd" },
      total_revenue:     { $sum:  "$total_price_usd" },
      total_orders:      { $sum:  1 },
      avg_profit_margin: { $avg:  "$profit_margin_percent" },
      avg_order_value:   { $avg:  "$total_price_usd" }
    }
  },
  { $sort:  { total_profit: -1 } },
  { $limit: 10 },
  {
    $project: {
      country:           "$_id",
      total_profit:      { $round: ["$total_profit",      2] },
      total_revenue:     { $round: ["$total_revenue",     2] },
      total_orders:      1,
      avg_profit_margin: { $round: ["$avg_profit_margin", 2] },
      avg_order_value:   { $round: ["$avg_order_value",   2] },
      _id: 0
    }
  }
]).forEach(printjson);


// ────────────────────────────────────────────────────────────
// Q3: Monthly Revenue Trend Analysis
//     Revenue, orders, avg order value, and weekend vs
//     weekday split per year-month
// ────────────────────────────────────────────────────────────
print("\n=== Q3: Monthly Revenue Trend Analysis ===");
db.orders.aggregate([
  {
    $group: {
      _id:             { year: "$order_year", month: "$order_month" },
      total_revenue:   { $sum:  "$total_price_usd" },
      total_profit:    { $sum:  "$profit_usd" },
      total_orders:    { $sum:  1 },
      avg_order_value: { $avg:  "$total_price_usd" },
      weekend_orders:  { $sum:  { $cond: [{ $eq: ["$is_weekend", "Yes"] }, 1, 0] } },
      weekday_orders:  { $sum:  { $cond: [{ $eq: ["$is_weekend", "No"]  }, 1, 0] } }
    }
  },
  {
    $addFields: {
      weekend_pct: { $round: [
        { $multiply: [{ $divide: ["$weekend_orders", "$total_orders"] }, 100] }, 2
      ]}
    }
  },
  { $sort: { "_id.year": 1, "_id.month": 1 } },
  {
    $project: {
      year:            "$_id.year",
      month:           "$_id.month",
      total_revenue:   { $round: ["$total_revenue",   2] },
      total_profit:    { $round: ["$total_profit",    2] },
      total_orders:    1,
      avg_order_value: { $round: ["$avg_order_value", 2] },
      weekend_orders:  1,
      weekday_orders:  1,
      weekend_pct:     1,
      _id: 0
    }
  }
]).forEach(printjson);


// ────────────────────────────────────────────────────────────
// Q4: Payment Method Revenue Analysis
//     Revenue, order volume, payment success rate,
//     and avg discount per payment method
// ────────────────────────────────────────────────────────────
print("\n=== Q4: Payment Method Revenue Analysis ===");
db.orders.aggregate([
  {
    $group: {
      _id:             "$payment_method",
      total_revenue:   { $sum:  "$total_price_usd" },
      total_orders:    { $sum:  1 },
      avg_order_value: { $avg:  "$total_price_usd" },
      paid_count:      { $sum:  { $cond: [{ $eq: ["$payment_status", "Paid"]    }, 1, 0] } },
      pending_count:   { $sum:  { $cond: [{ $eq: ["$payment_status", "Pending"] }, 1, 0] } },
      avg_discount:    { $avg:  "$discount_percent" },
      total_profit:    { $sum:  "$profit_usd" }
    }
  },
  {
    $addFields: {
      success_rate: { $round: [
        { $multiply: [{ $divide: ["$paid_count", "$total_orders"] }, 100] }, 2
      ]}
    }
  },
  { $sort: { total_revenue: -1 } },
  {
    $project: {
      payment_method:  "$_id",
      total_revenue:   { $round: ["$total_revenue",   2] },
      total_orders:    1,
      avg_order_value: { $round: ["$avg_order_value", 2] },
      paid_count:      1,
      pending_count:   1,
      success_rate:    1,
      avg_discount:    { $round: ["$avg_discount",    2] },
      total_profit:    { $round: ["$total_profit",    2] },
      _id: 0
    }
  }
]).forEach(printjson);

// ────────────────────────────────────────────────────────────
// Q1: Revenue Analysis by Country
//     Top 10 countries by total revenue with profit margin
// ────────────────────────────────────────────────────────────
print("\n=== Q1: Revenue Analysis by Country ===");
db.orders.aggregate([
  {
    $group: {
      _id:               "$country",
      total_revenue:     { $sum:  "$total_price_usd" },
      total_orders:      { $sum:  1 },
      avg_profit_margin: { $avg:  "$profit_margin_percent" },
      total_profit:      { $sum:  "$profit_usd" }
    }
  },
  { $sort: { total_revenue: -1 } },
  { $limit: 10 },
  {
    $project: {
      country:           "$_id",
      total_revenue:     { $round: ["$total_revenue",     2] },
      total_orders:      1,
      avg_profit_margin: { $round: ["$avg_profit_margin", 2] },
      total_profit:      { $round: ["$total_profit",      2] },
      _id: 0
    }
  }
]).forEach(printjson);


// ────────────────────────────────────────────────────────────
// Q2: Product Category Profitability Analysis
//     Top 10 category/sub-category by average profit margin
// ────────────────────────────────────────────────────────────
print("\n=== Q2: Product Category Profitability Analysis ===");
db.orders.aggregate([
  {
    $group: {
      _id:               { category: "$category", sub_category: "$sub_category" },
      total_revenue:     { $sum:  "$total_price_usd" },
      total_profit:      { $sum:  "$profit_usd" },
      avg_profit_margin: { $avg:  "$profit_margin_percent" },
      avg_rating:        { $avg:  "$product_rating_avg" },
      total_orders:      { $sum:  1 }
    }
  },
  { $sort: { avg_profit_margin: -1 } },
  { $limit: 10 },
  {
    $project: {
      category:          "$_id.category",
      sub_category:      "$_id.sub_category",
      total_revenue:     { $round: ["$total_revenue",     2] },
      total_profit:      { $round: ["$total_profit",      2] },
      avg_profit_margin: { $round: ["$avg_profit_margin", 2] },
      avg_rating:        { $round: ["$avg_rating",        2] },
      total_orders:      1,
      _id: 0
    }
  }
]).forEach(printjson);


// ────────────────────────────────────────────────────────────
// Q3: Customer Segment Purchase Behaviour
//     Average order value, loyalty score, discount by segment
// ────────────────────────────────────────────────────────────
print("\n=== Q3: Customer Segment Purchase Behaviour ===");
db.orders.aggregate([
  {
    $group: {
      _id:              "$customer_segment",
      total_orders:     { $sum:  1 },
      avg_order_value:  { $avg:  "$total_price_usd" },
      total_revenue:    { $sum:  "$total_price_usd" },
      avg_loyalty:      { $avg:  "$customer_loyalty_score" },
      avg_discount:     { $avg:  "$discount_percent" },
      avg_rating_given: { $avg:  "$rating" }
    }
  },
  { $sort: { avg_order_value: -1 } },
  {
    $project: {
      segment:          "$_id",
      total_orders:     1,
      avg_order_value:  { $round: ["$avg_order_value",  2] },
      total_revenue:    { $round: ["$total_revenue",    2] },
      avg_loyalty:      { $round: ["$avg_loyalty",      2] },
      avg_discount:     { $round: ["$avg_discount",     2] },
      avg_rating_given: { $round: ["$avg_rating_given", 2] },
      _id: 0
    }
  }
]).forEach(printjson);


// ────────────────────────────────────────────────────────────
// Q4: Payment Method Fraud Risk Analysis
//     Average fraud risk score and high-risk order count
//     per payment method (high-risk = fraud_risk_score > 70)
// ────────────────────────────────────────────────────────────
print("\n=== Q4: Payment Method Fraud Risk Analysis ===");
db.orders.aggregate([
  {
    $group: {
      _id:             "$payment_method",
      total_orders:    { $sum:  1 },
      avg_fraud_risk:  { $avg:  "$fraud_risk_score" },
      high_risk_count: { $sum:  { $cond: [{ $gt: ["$fraud_risk_score", 70] }, 1, 0] } },
      total_revenue:   { $sum:  "$total_price_usd" }
    }
  },
  {
    $addFields: {
      high_risk_pct: { $round: [
        { $multiply: [{ $divide: ["$high_risk_count", "$total_orders"] }, 100] }, 2
      ]}
    }
  },
  { $sort: { avg_fraud_risk: -1 } },
  {
    $project: {
      payment_method:  "$_id",
      total_orders:    1,
      avg_fraud_risk:  { $round: ["$avg_fraud_risk",  2] },
      high_risk_count: 1,
      high_risk_pct:   1,
      total_revenue:   { $round: ["$total_revenue",   2] },
      _id: 0
    }
  }
]).forEach(printjson);
