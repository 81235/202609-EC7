# EC7 Individual Submission Notes

**Student:** Charlene Waitara  
**Registration Number:** 081235  
**Submission:** Completed independently  
**GitHub Repository:** [https://github.com/81235/202609-EC7](https://github.com/81235/202609-EC7)  
**Working Branch:** `main`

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
- RPostgres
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

**Video link:** [Charlene's EC7 Presentation](https://screenrec.com/share/SAJ5UD0q1Q)

Allan Gesora link: https://youtu.be/5M5gUKmJ4v0?si=xUSG0ooQI89qkcEJ

The completed individual video demonstration explains the pipeline and the work undertaken. It covers:

 PostgreSQL as the source database.
 How database changes are captured using Debezium.
 How Kafka and Kafka Connect support the data pipeline.
 How records reach ClickHouse.
 The role of the three Kafka brokers in resilience.
 R connecting to the databases using ODBC and being used for analysis.

The video was prepared in accordance with the lecturer's five-minute limit. The Power BI dashboard is treated as a separate deliverable to be submitted later.

## 9. Conclusion

Completing this project gave me practical experience in building a data pipeline from an operational database through a change-data-capture and streaming architecture into an analytical database.

I gained experience configuring services, transferring and validating data, connecting analytical tools to databases, performing statistical analysis, benchmarking query performance, troubleshooting technical issues and documenting results.

Completing the work independently strengthened my ability to manage a multi-component technical project, investigate problems, recover from configuration and environment issues, validate results and use Git and GitHub to maintain and submit my work.