# Synthetic DBMS Study Notes

These original sample notes support local retrieval checks. They are synthetic
educational fixtures, not a copy of a course handout.

## Primary Keys

A primary key uniquely identifies each row in a relational table. A primary
key value must be unique and must not be null. A table has one primary key,
which may contain one column or a combination of columns.

## Foreign Keys

A foreign key links rows in one table to a key in another table. It helps keep
relationships valid by rejecting references to rows that do not exist.

## Normalization

Normalization organizes relational tables to reduce repeated facts and avoid
update anomalies. First normal form stores atomic values and avoids repeating
groups. Higher normal forms build on this idea to reduce dependencies that can
cause inconsistent updates.

## Transactions

A transaction groups database operations into one logical unit. Atomicity
means all operations in the transaction succeed together or are rolled back.
Consistency preserves database rules. Isolation limits interference between
concurrent transactions. Durability means committed changes persist.
