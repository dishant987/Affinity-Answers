# Tiger Taxonomy Queries

This document contains SQL queries used to explore tiger-related data in the taxonomy table.

---

## 🐯 1. How many types of tigers exist in the taxonomy table?

Use the following SQL query to count all tiger types based on their biological classification (`Panthera tigris`):

```sql
SELECT COUNT(*) AS tiger_types
FROM taxonomy
WHERE species LIKE 'Panthera tigris%';
```

Use the following SQL query to retrieve its `ncbi_id` from the taxonomy table:

```sql
SELECT ncbi_id
FROM taxonomy
WHERE species = 'Panthera tigris sumatrae';
```

---

## 🔗 b) Columns Used to Connect Tables in the Database

Based on the database relationship diagram, the following columns can be used to join tables:

### 🔄 Table Relationships and Join Columns

#### **rfamseq ↔ full_region**

```text
rfamseq.rfamseq_acc = full_region.rfamseq_acc
```

#### **family ↔ full_region**

```text
family.rfam_acc = full_region.rfam_acc
```

#### **family ↔ clan_membership**

```text
family.rfam_acc = clan_membership.rfam_acc
```

#### **clan ↔ clan_membership**

```text
clan.rfam_acc = clan_membership.rfam_acc
```

#### **taxonomy ↔ rfamseq**

```text
taxonomy.ncbi_id = rfamseq.ncbi_id
```

---

## 🌾 c) Which Type of Rice Has the Longest DNA Sequence?

To determine which rice species has the longest DNA sequence, we use:

- **taxonomy table** → to identify rice species
- **rfamseq table** → contains sequence length information

### ✅ SQL Query

Use the following query to find the rice species with the longest DNA sequence:

```sql
SELECT t.species, r.length
FROM taxonomy t
JOIN rfamseq r ON r.ncbi_id = t.ncbi_id
WHERE t.species LIKE 'Oryza%'
ORDER BY r.length DESC
LIMIT 1;
```

## 🌾 d): Paginated Query for Family DNA Sequence Lengths

We want to paginate a list of the **family names** and their **longest DNA sequence lengths** (in descending order of length).  
Only families that have DNA sequence lengths **greater than 1,000,000** are included.

### Requirements

- Return results for the **9th page**
- **15 results per page**
- Results must include:
  - Family accession ID
  - Family name
  - Maximum sequence length

## Step 1: Start From the Requirement

The requirement specifies we need:

- **Family accession ID**
- **Family name**

### Identifying the Source Table

Since both required fields exist in the `family` table, we can begin by selecting them directly.

### Example Query

```sql
SELECT
    f.rfam_acc,  -- family accession ID
    f.rfam_id    -- family name / ID
FROM family f;
```

## Step 2: Add Max DNA Sequence Length

We also need the **maximum DNA sequence length** for each family.

- Sequence lengths come from `rfamseq.length`
- Families link to sequences through `full_region`

- `family` doesn’t store sequence lengths
- `rfamseq` stores lengths, but isn’t directly linked
- `full_region` connects them, so we join through it to reach the lengths

### Query Example

```sql
SELECT
    f.rfam_acc,
    f.rfam_id,
    MAX(r.length) AS max_length
FROM family f
JOIN rfamseq r ON r.rfamseq_acc IN (
    SELECT rfamseq_acc
    FROM full_region
    WHERE rfam_acc = f.rfam_acc
);
```

## Step 3: Group Results Per Family

To ensure we get **one row per family**, the MAX length must be calculated per group.

### Query Example

```sql
SELECT
    f.rfam_acc,
    f.rfam_id,
    MAX(r.length) AS max_length
FROM family f
JOIN rfamseq r ON r.rfamseq_acc IN (
    SELECT rfamseq_acc
    FROM full_region
    WHERE rfam_acc = f.rfam_acc
)
GROUP BY
    f.rfam_acc,
    f.rfam_id;
```

## Step 4: Filter Lengths > 1,000,000

Since the filter applies to the aggregated value, we use **HAVING**, not WHERE.

### Query Example

```sql

SELECT
    f.rfam_acc,
    f.rfam_id,
    MAX(r.length) AS max_length
FROM family f
JOIN rfamseq r ON r.rfamseq_acc IN (
    SELECT rfamseq_acc
    FROM full_region
    WHERE rfam_acc = f.rfam_acc
)
GROUP BY
    f.rfam_acc,
    f.rfam_id
HAVING
    MAX(r.length) > 1000000;

```

## Step 5: Order by Max Length (Descending)

Sort results by the maximum sequence length, largest first.

### Query Example

```sql

SELECT
    f.rfam_acc,
    f.rfam_id,
    MAX(r.length) AS max_length
FROM family f
JOIN rfamseq r ON r.rfamseq_acc IN (
    SELECT rfamseq_acc
    FROM full_region
    WHERE rfam_acc = f.rfam_acc
)
GROUP BY
    f.rfam_acc,
    f.rfam_id
HAVING
    MAX(r.length) > 1000000
ORDER BY
    max_length DESC;

```

## Step 6(Final): Pagination (9th Page, 15 Results Per Page)

Page size = **15**  
Page number = **9**  
Offset = `(9 - 1) * 15 = 120`

### Query Example

```sql

SELECT
    f.rfam_acc,
    f.rfam_id,
    MAX(r.length) AS max_length
FROM family f
JOIN rfamseq r ON r.rfamseq_acc IN (
    SELECT rfamseq_acc
    FROM full_region
    WHERE rfam_acc = f.rfam_acc
)
GROUP BY
    f.rfam_acc,
    f.rfam_id
HAVING
    MAX(r.length) > 1000000
ORDER BY
    max_length DESC
LIMIT 15 OFFSET 120;
```
