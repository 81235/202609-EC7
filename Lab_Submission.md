# EC7 Individual Submission Notes

**Student:** Charlene Waitara  
**Registration Number:** 081235  
**Submission:** Completed independently  
**GitHub Repository:** [https://github.com/81235/202609-EC7](https://github.com/81235/202609-EC7)  
**Working Branch:** `main`
**Evidence:** [EC7 — Lab Submission](4_data_analytics/evidence/)
---

## 1. Introduction

This project involved building a data pipeline that captures, transfers, transforms and analyses order data using different data engineering and analytics technologies.

The work covered two main areas:

**Part 3 — Data Engineering:** Building a pipeline using PostgreSQL, Debezium, Kafka, Kafka Connect and ClickHouse.

**Part 4 — Data Analytics:** Transferring and validating data, connecting databases to R through ODBC, conducting analysis and preparing a Quarto report.

I completed the project independently, following the lecturer's instruction for an individual submission. This meant that I was responsible for the entire process, including setting up the environment, configuring services, writing and testing code, troubleshooting errors, validating results, documenting the work and managing the GitHub repository.

The project required me to combine several technologies and understand how they work together rather than treating each tool as a separate exercise.

## 2. Part 3 — Data Engineering

### 2.1 Environment and infrastructure setup

I began by preparing the development environment and using Docker and Docker Compose to run the services required by the data pipeline.

The main services included:

PostgreSQL as the source database.
 Three Kafka brokers for message distribution and broker resilience.
 Kafka Connect for managing data integration.
 Debezium for capturing database changes.
 ClickHouse as the destination analytical database.

I had to understand how the containers depended on one another and how to check whether the services were running correctly.

I also worked with container names, Docker networks, volumes and service configurations. During troubleshooting, I learned that restarting a container does not necessarily resolve a problem with the data stored in its volume. It was important to distinguish between the container itself and the persistent data associated with it.

I also had to be careful about working in the correct project directory. The repository contained a nested folder with the actual Git repository, so I learned to confirm the working directory and Git repository root before carrying out Git or filesystem operations.

### 2.2 PostgreSQL and Change Data Capture

One of the main concepts I worked through was Change Data Capture (CDC).

PostgreSQL acted as the source database. Debezium captured changes using PostgreSQL's write-ahead log (WAL), allowing changes to be published to Kafka rather than requiring repeated full database transfers.

The Kafka topic used for the order changes was:

`dbserver1.public.orders`

The connector was configured as:

`orders-postgres-connector`

I had to configure the connector and check its status rather than assuming that registration alone meant it was working. I verified that the connector reached a running state and that the expected Kafka topic was available.

An important part of this process was understanding the relationship between PostgreSQL's logical replication configuration, the publication, the WAL and Debezium's ability to capture changes.

### 2.3 Kafka brokers and Kafka Connect

I configured three Kafka brokers and worked with Kafka Connect to manage the connection between the source database and the streaming pipeline.

This helped me understand that Kafka is not simply a storage location for records. It is a distributed event-streaming platform through which services can publish and consume changes.

I also learned the importance of checking the health of Kafka Connect and its connectors independently of the Kafka brokers.

The Kafka Connect environment reported version 3.7.0. I checked the connector status and topic information while troubleshooting the pipeline.

Working with multiple brokers helped me understand the purpose of broker resilience and why a distributed setup is useful when one broker becomes unavailable.

### 2.4 Data transformation

I worked on transforming the incoming order records before they were stored in ClickHouse.

The transformations included:

 Mapping `client_fname` to `customer_name`.
 Creating `is_bulk_order` based on whether `order_quantity` was greater than five.
 Handling the conversion from Lagos time to Nairobi time.
 Adding a `processed_at` timestamp.
 Handling snapshot, insert, update and delete CDC operations.
 Skipping delete events according to the intended transformation logic.
 Handling Kafka tombstone records safely.

I also worked with ClickHouse's `ReplacingMergeTree` engine, using `processed_at` as the version column to support replacement of older versions of records.

This stage taught me that data transformation is not only about changing column names. It also involves understanding the meaning of each event, preserving the correct data types and handling special cases such as deletes and tombstones.

### 2.5 Challenges and troubleshooting

The data engineering stage involved several connected services, so an issue in one component could affect the rest of the pipeline.

I had to check Docker container states, connector health, Kafka topics and destination database contents when something did not behave as expected.

I also encountered problems with the ClickHouse environment and its stored data. Rather than assuming that restarting the original container would fix everything, I worked through the recovery process and used a fresh ClickHouse instance for the later Lab 4 work. I kept the existing data and recovery considerations separate while checking the new destination.

Another challenge involved troubleshooting the transformer environment. A diagnostic command using `pgrep` did not work because the utility was not available in the container. This taught me that commands available on my host computer cannot automatically be assumed to exist inside a minimal Docker container.

I also had to work through environment configuration, including creating the local `.env` file from the supplied example and correcting PostgreSQL connection credentials. I learned to keep actual credentials out of Git and to use environment variables instead of hardcoding secrets.

These experiences made me more careful about checking logs, container health, connector status and actual database records before deciding that a pipeline stage had succeeded.

## 3. Part 4 — Data Analytics

### 3.1 PostgreSQL to ClickHouse data transfer

The next stage involved transferring order data from PostgreSQL into ClickHouse.

I worked with Python scripts to generate and transfer data. The data-generation process used:

`TOTAL_ROWS = 500,000`

`BATCH_SIZE = 5,000`

The destination also contained the earlier snapshot records.

I initially validated the transfer using the existing records and later generated and transferred the additional 500,000 records.

The final validated counts were:

| Database | Record count |
|---|---:|
| PostgreSQL | 551,497 |
| ClickHouse | 551,497 |

The matching counts confirmed that the expected records were present in both databases at the time of validation.

I learned that data transfer should be checked using actual source and destination queries. A script completing without an error is not enough evidence that the data arrived correctly.

I also encountered increasing row counts while working through the transfer and pipeline. This made it important to distinguish the intended `orders` table from backup or replay data and to validate the correct table before reporting a final result.

### 3.2 Connecting R to the databases using ODBC

I then moved to R for the analytics work.

I configured database connections using:

- DBI
- odbc
- RPostgrese
- ClickHouse ODBC Driver
- PostgreSQL ODBC Driver

I used environment variables for database credentials rather than placing passwords directly in the analysis code.

I worked through issues involving the R working directory and loading environment variables. I learned that the location from which an R script runs affects whether it can find project files and configuration files.

I checked that both database connections were valid using `DBI::dbIsValid()` and then queried the databases to verify that the expected records could be accessed.

This stage helped me understand how R can connect to different database systems and retrieve data for analysis.

### 3.3 Exploratory and statistical analysis

Using R, I worked on analysing the order data and preparing queries to investigate business patterns.

The analysis included:

 Examining order records and quantities.
 Grouping and summarising records.
 Exploring order patterns across products and time.
 Comparing selected categories of items.
 Applying a Welch two-sample t-test.
 Applying a chi-square test.

I also worked with SQL queries inside R to retrieve data directly from ClickHouse.

During the statistical analysis, I refined the comparison categories so that the tests reflected the intended item groupings. This helped me understand that the way data is grouped and sampled affects the interpretation of statistical results.

### 3.4 PostgreSQL and ClickHouse benchmarking

I compared query performance between PostgreSQL and ClickHouse using the same analytical query.

I refined the benchmark approach to use repeated, warmed-up executions and median execution times rather than relying on a single query run.

In the recorded benchmark run, the approximate results were:

| Database | Median query time |
|---|---:|
| PostgreSQL | 174 ms |
| ClickHouse | 51.1 ms |

ClickHouse was faster in this particular test. This helped demonstrate why a column-oriented analytical database can be useful for analytical workloads.

I also learned that a benchmark must be interpreted in context. Performance depends on the query, data, environment and execution conditions, so the result should not be presented as a universal performance guarantee.

### 3.5 Pipeline timestamp and latency analysis

I also investigated the difference between `received_at` and `processed_at`.

The analysis grouped records by operation and item to examine the timestamp differences.

Some results were unusually large. After examining the timestamps, I recognised that the synthetic dataset contained historical timestamps and that records had been transferred later.

This meant that the calculated difference did not necessarily represent the actual time taken by Kafka, Debezium and ClickHouse to process and deliver an event.

I revised the interpretation in the Quarto report so that it clearly distinguished stored timestamp differences from actual live CDC processing latency.

This was an important learning experience. I realised that a calculation can be technically correct but still be misleading if the meaning and origin of the timestamps are not understood.

A more accurate live CDC latency test would require measuring timestamps at the relevant stages of event capture and processing.

### 3.6 Quarto report preparation

I documented the analytics work in:

`lab4_analytics_with_odbc_quarto.qmd`

The report included the database connections, data validation, analysis, statistical tests, benchmarking and interpretation of results.

I configured Quarto to generate HTML and DOCX outputs.

I worked through several issues during this process:

 Correcting the working directory so that the project files and environment configuration could be found.
 Ensuring the required R packages were available without unnecessarily reinstalling packages that were already installed.
 Correcting environment-variable loading for database connections.
 Fixing a missing `pg_count` object in the database validation section.
 Reviewing the interpretation of the latency results.
 Rendering the report again after making changes.

I confirmed that the HTML and DOCX reports rendered successfully and checked that the author information and expected row counts appeared in the generated documents.

This process taught me that a report is not complete simply because the source file looks correct. It must execute successfully and the generated outputs must be checked.

## 4. Challenges and How I Addressed Them

The project required continuous troubleshooting. Some of the most important challenges were:

**Docker and container management**

I had to distinguish between running and stopped containers, understand the role of persistent volumes and check which ClickHouse instance contained the data I intended to use. I used a fresh ClickHouse instance for the later analytics work and validated the destination table rather than relying on container status alone.

**Missing tools inside containers**

A diagnostic command using `pgrep` was unavailable in the container. This taught me to account for the differences between a full host environment and a minimal container environment.

**Database configuration and credentials**

I worked through missing environment configuration and incorrect PostgreSQL credentials. I used the supplied environment example to prepare the local configuration and kept credentials out of the repository.

**R working directory and environment variables**

R initially had difficulty finding the required project files and loading the environment configuration. I corrected the working directory and checked that the database variables were available before connecting.

**Missing R objects**

The Quarto report encountered an error because `pg_count` was not available when the relevant section ran. I corrected the database count setup and reran the report.

**Data validation and increasing row counts**

The record count increased as additional data was generated and transferred. I learned to identify the correct source and destination tables, distinguish backup data from the intended table and compare counts before reporting the final result.

**Latency interpretation**

The timestamp analysis produced very large values. I investigated the historical timestamps and revised the report so that it did not incorrectly describe timestamp differences as actual live pipeline processing delays.

**Git repository location**

The project contained a nested repository directory. I learned to confirm `pwd` and `git rev-parse --show-toplevel` before performing Git operations so that I did not accidentally work in the wrong directory.

**Unverified Git commits and recovery**

During the project, I discovered that some of my GitHub commits were showing as unverified. I investigated the issue rather than leaving the commits in that state.

The problem involved the Git author/committer identity and commit-signing configuration. My earlier Git email did not match the verified email associated with my GitHub account.

I corrected the Git author and committer email to my verified GitHub email and configured SSH commit signing using my ED25519 public signing key. I also checked that commit signing was enabled.

Because I needed to protect the existing project work while correcting the history, I backed up my work and worked through the required rebase process. I then checked the commit history and signature verification.

The corrected commits showed a valid SSH signature. This experience taught me that a commit being pushed to GitHub does not automatically mean it is verified. Git identity, signing configuration and the verification result all need to be checked.

It also taught me the importance of creating backups before changing Git history and verifying the remote repository after pushing.

## 5. What I Learned

The most important lessons I gained from this project include:

1. **Data engineering is a connected process.** Each service in a pipeline depends on the correct configuration and operation of other services.
2. **CDC reduces the need for repeated full data transfers.** It allows changes in a source database to be captured and streamed to other systems.
3. **Kafka supports distributed event streaming.** Working with multiple brokers helped me understand message distribution and resilience.
4. **Data transformation requires careful handling.** Field mappings, timestamps, operation types and tombstone records can affect the correctness of the destination data.
5. **Docker requires awareness of containers and volumes.** Restarting a container and recovering persistent data are not necessarily the same thing.
6. **Data validation is essential.** Matching row counts and inspecting records are important checks after data movement.
7. **ODBC makes database access possible across analytical tools.** I used it to connect R to ClickHouse while also working with PostgreSQL.
8. **Statistical results need interpretation.** Running a test is not enough; the results must be understood in the context of the data.
9. **Benchmarking should be controlled.** Using the same query and repeated measurements makes comparisons more meaningful.
10. **Timestamps must be interpreted carefully.** A difference between two stored timestamps does not automatically measure pipeline processing time.
11. **Quarto reports must be tested.** The source document and rendered outputs both need to be checked.
12. **Version control requires care.** Git identity, commit signing, backups, rebasing and remote verification are important parts of managing project work.
13. **Independent project work develops troubleshooting skills.** Working through the problems helped me understand not just how to execute commands, but why they were needed and how to verify their results.

## 6. Project Deliverables

The completed project work includes:

- Docker and service configuration for the data engineering pipeline.
- PostgreSQL, Debezium, Kafka and Kafka Connect configuration.
- Data transformation and ClickHouse integration.
- Python data-generation and transfer scripts.
- PostgreSQL and ClickHouse record-count validation.
- R database connection and analytics code.
- Quarto source report.
- Rendered HTML and DOCX analytics reports.
- Supporting evidence screenshots submitted through Google Classroom.
- GitHub source code and project documentation.

**Power BI dashboard:** This is a separate analytics deliverable and will be committed and submitted later. It is not being represented as part of the completed submission at this stage.

## 7. GitHub Repository

The source code and project documentation are available here:

**Repository:**  
[https://github.com/81235/202609-EC7](https://github.com/81235/202609-EC7)

**Working branch:**  
`main`

[View the main branch on GitHub](https://github.com/81235/202609-EC7/tree/main)

I used the main branch throughout the project and did not maintain a separate development branch.

## 8. Individual Video Demonstration

**Video link:** [Charlene's EC7 Presentation](https://screenrec.com/share/SAJ5UD0q1Q) AND [Data Capture/ClickHouse](https://screenrec.com/share/GSKCcTNMHk)

Allan Gesora link: https://youtu.be/5M5gUKmJ4v0?si=xUSG0ooQI89qkcEJ

The completed individual video demonstration explains the pipeline and the work undertaken. It covers:

 PostgreSQL as the source database.
 How database changes are captured using Debezium.
 How Kafka and Kafka Connect support the data pipeline.
 How records reach ClickHouse.
 The role of the three Kafka brokers in resilience.
 R connecting to the databases using ODBC and being used for analysis.



# 9. EC7 — Data Engineering and Data Analytics Exercises

## Part 1: Data Engineering

### 1. Add an `item_category` field to the transformer


The transformer needs to classify each order into one of two categories:

- Meat-Based Dishes
- Vegetable-Based Dishes

The classification should be based on the `item` field. The transformer must then be rebuilt and the new field verified in ClickHouse.

This task remains outstanding.

### 2. Identify the item with the highest total quantity ordered

**SQL query:**

```sql
SELECT
    item,
    SUM(order_quantity) AS total_quantity
FROM orders
WHERE operation != 'DELETE'
GROUP BY item
ORDER BY total_quantity DESC
LIMIT 1;
```

**Result:**

- Item: Matoke
- Total quantity ordered: 344,209

**Answer:**

Matoke had the highest total quantity ordered, with 344,209 units. This was determined by grouping the orders by item, calculating the sum of the order quantities, and sorting the results in descending order. DELETE operations were excluded to avoid counting deleted records.

### 3. Measure pipeline latency

The pipeline latency is the time difference between when an order is received in PostgreSQL and when it is processed in ClickHouse.

The calculation is:

```sql
dateDiff('second', received_at, processed_at)
```

**Important observation:**

The dataset contains historical or synthetic `received_at` timestamps, while `processed_at` reflects later processing dates. Therefore, the large differences observed in the existing dataset do not represent actual real-time Kafka/Debezium processing latency.

**Answer:**

Pipeline latency measures the time taken for a database change to travel through Debezium, Kafka and the transformer before being stored in ClickHouse. The timestamps in the existing dataset cannot provide a reliable measurement of live pipeline latency because the source timestamps are historical. A valid live measurement would require inserting a new PostgreSQL record and comparing its source timestamp with its ClickHouse processing timestamp.

### 4. Inspect the PostgreSQL replication slot

The following command was executed:

```bash
docker exec de-postgres psql -U lab_user -d lab_db \
  -c "SELECT slot_name, plugin, active, restart_lsn FROM pg_replication_slots;"
```

**Observed result:**

| Field | Result |
|---|---|
| Slot name | debezium_slot |
| Plugin | pgoutput |
| Active | true |
| Restart LSN | 0/C57DDC8 |

**Answer:**

The PostgreSQL replication slot `debezium_slot` uses the `pgoutput` plugin and is active, indicating that Debezium is connected and consuming changes.

If the Debezium connector stops, the replication slot may become inactive while retaining the WAL records needed for replication. If it remains inactive for an extended period, PostgreSQL WAL files can accumulate and consume disk space. This may eventually fill the server's storage.

Replication slots should therefore be monitored, and unused slots should only be removed after confirming that they are no longer required.

### 5. Test Kafka broker failure and recovery

**Test performed:**

1. Verified that Kafka brokers 1, 2 and 3 and Kafka Connect were healthy.
2. Stopped broker 3 using `docker stop de-kafka3`.
3. Verified that brokers 1 and 2 and Kafka Connect remained running. [📸 Screenshot 12 — Kafka Broker 3 Stopped](4_data_analytics/evidence/12_kafka3_stopped_brokers_healthy.PNG)
4. Checked the Debezium connector status.
5. Confirmed that the connector and its task both reported `RUNNING`.
6. Restarted broker 3.
7. Verified that all three brokers returned to a healthy state. [📸 Screenshot 13 — Kafka Broker 3 Restored](4_data_analytics/evidence/13_kafka3_restored.PNG)

**Answer:**

I stopped Kafka broker 3 while the pipeline was running. Brokers 1 and 2 and Kafka Connect remained operational. I checked the Debezium source connector and confirmed that both the connector and its task remained in the RUNNING state. I then restarted broker 3 and verified that all three brokers returned to a healthy state.

This demonstrated the cluster's recovery from a broker interruption and the continued availability of the source connector. However, the connector status alone does not prove that all producers and consumers continued processing messages without interruption.


---

## Part 2: Data Analytics

### 1. Calculate average pipeline latency for each item

The average latency can be calculated in ClickHouse using:

```sql
SELECT
    item,
    AVG(dateDiff('second', received_at, processed_at))
        AS average_latency_seconds
FROM orders
WHERE operation != 'DELETE'
  AND processed_at > received_at
GROUP BY item
ORDER BY average_latency_seconds DESC;
```

**Explanation:**

The query calculates the time difference between `received_at` and `processed_at` for each record, groups the results by item, and calculates the average latency for each item.

**Which item has the highest average latency?**

This requires the actual query output and has not yet been verified.

**Possible explanations for differences:**

Differences in average processing time may result from when records entered the pipeline, processing workload, message volume, and historical source timestamps. In this dataset, historical timestamps make it inappropriate to interpret the calculated differences as actual live processing latency.

### 2. Extrapolate query performance to 50 million rows

**Benchmark results previously obtained:**

| Database | Median query time |
|---|---:|
| PostgreSQL | 174 ms |
| ClickHouse | 51.1 ms |

ClickHouse was approximately 3.4 times faster than PostgreSQL in the benchmark.

**Calculation for PostgreSQL:**

Assuming a 500,000-row query takes 174 milliseconds:

\[
\frac{50,000,000}{500,000}=100
\]

\[
174 \times 100 = 17,400\text{ ms}
\]

\[
=17.4\text{ seconds}
\]

**Answer:**

If PostgreSQL takes 174 milliseconds to process a query involving 500,000 rows, a simple linear extrapolation estimates approximately 17.4 seconds for 50 million rows.

PostgreSQL can handle large datasets, but performance depends on indexing, hardware, query complexity, memory, and database configuration. For large-scale analytical workloads involving extensive scans and aggregations, ClickHouse may be more suitable because it is designed for analytical processing.

The estimate is theoretical and assumes that performance scales linearly; actual execution time may differ.

![Screenshot 11 — 50 Million Row Extrapolation](4_data_analytics/evidence/11_50_million_row_performance_extrapolation.png)
---

## Overall Conclusion

The exercises demonstrate the integration of PostgreSQL, Debezium, Kafka and ClickHouse in a data engineering pipeline, alongside analytical querying and performance benchmarking.

The replication slot inspection confirmed that Debezium was actively connected. The Kafka broker test demonstrated that the source connector remained operational during a broker interruption and that the stopped broker could be restored.

The analytical query identified Matoke as the item with the highest total quantity ordered, at 344,209 units. The database benchmark showed that ClickHouse was approximately 3.4 times faster than PostgreSQL for the tested analytical workload.

Two tasks still require completion or additional evidence: implementing and verifying the `item_category` transformer field, and obtaining actual latency query results. Historical timestamp differences should not be presented as genuine live pipeline latency.


## 10. Conclusion

Completing this project gave me practical experience in building a data pipeline from an operational database through a change-data-capture and streaming architecture into an analytical database.

I gained experience configuring services, transferring and validating data, connecting analytical tools to databases, performing statistical analysis, benchmarking query performance, troubleshooting technical issues and documenting results.

Completing the work independently strengthened my ability to manage a multi-component technical project, investigate problems, recover from configuration and environment issues, validate results and use Git and GitHub to maintain and submit my work.