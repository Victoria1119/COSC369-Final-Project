// integers.cypher - COSC 369 Final, Question 3 (Neo4j)
// Builds a graph of integers, their prime factors (with exponents on the
// HAS_FACTOR relationships) and classification categories, then classifies
// each integer by counting its HAS_FACTOR relationships.
// Run each step separately in the Neo4j Aura Query tab.

// Step 0 (optional): start over
MATCH (n) DETACH DELETE n;

// Step 1: integers, primes and factor relationships
UNWIND [
  {n:7, p:7, e:1}, {n:12, p:2, e:2}, {n:12, p:3, e:1},
  {n:15, p:3, e:1}, {n:15, p:5, e:1}, {n:16, p:2, e:4},
  {n:27, p:3, e:3}, {n:30, p:2, e:1}, {n:30, p:3, e:1},
  {n:30, p:5, e:1}, {n:36, p:2, e:2}, {n:36, p:3, e:2},
  {n:42, p:2, e:1}, {n:42, p:3, e:1}, {n:42, p:7, e:1},
  {n:49, p:7, e:2}, {n:60, p:2, e:2}, {n:60, p:3, e:1},
  {n:60, p:5, e:1}, {n:66, p:2, e:1}, {n:66, p:3, e:1},
  {n:66, p:11, e:1}, {n:70, p:2, e:1}, {n:70, p:5, e:1},
  {n:70, p:7, e:1}, {n:77, p:7, e:1}, {n:77, p:11, e:1},
  {n:105, p:3, e:1}, {n:105, p:5, e:1}, {n:105, p:7, e:1},
  {n:121, p:11, e:2}
] AS f
MERGE (i:Integer {value: f.n})
MERGE (p:Prime {value: f.p})
MERGE (i)-[:HAS_FACTOR {exponent: f.e}]->(p);

// Step 2: categories
UNWIND ['Prime', 'Prime Power', 'Semiprime', 'Sphenic', 'Square-free'] AS name
MERGE (:Category {name: name});

// Step 3: classification queries
// count(r) = different primes, sum(r.exponent) = total primes,
// max(r.exponent) = 1 means no prime is repeated

MATCH (i:Integer)-[r:HAS_FACTOR]->(:Prime)
WITH i, count(r) AS distinctPrimes, sum(r.exponent) AS totalPrimes
WHERE distinctPrimes = 1 AND totalPrimes = 1
MATCH (c:Category {name: 'Prime'})
MERGE (i)-[:IN_CATEGORY]->(c)
RETURN i.value AS Prime ORDER BY Prime;

MATCH (i:Integer)-[r:HAS_FACTOR]->(:Prime)
WITH i, count(r) AS distinctPrimes
WHERE distinctPrimes = 1
MATCH (c:Category {name: 'Prime Power'})
MERGE (i)-[:IN_CATEGORY]->(c)
RETURN i.value AS PrimePower ORDER BY PrimePower;

MATCH (i:Integer)-[r:HAS_FACTOR]->(:Prime)
WITH i, sum(r.exponent) AS totalPrimes
WHERE totalPrimes = 2
MATCH (c:Category {name: 'Semiprime'})
MERGE (i)-[:IN_CATEGORY]->(c)
RETURN i.value AS Semiprime ORDER BY Semiprime;

MATCH (i:Integer)-[r:HAS_FACTOR]->(:Prime)
WITH i, count(r) AS distinctPrimes, max(r.exponent) AS biggestExponent
WHERE distinctPrimes = 3 AND biggestExponent = 1
MATCH (c:Category {name: 'Sphenic'})
MERGE (i)-[:IN_CATEGORY]->(c)
RETURN i.value AS Sphenic ORDER BY Sphenic;

MATCH (i:Integer)-[r:HAS_FACTOR]->(:Prime)
WITH i, max(r.exponent) AS biggestExponent
WHERE biggestExponent = 1
MATCH (c:Category {name: 'Square-free'})
MERGE (i)-[:IN_CATEGORY]->(c)
RETURN i.value AS SquareFree ORDER BY SquareFree;

// Step 4: results as tables

MATCH (c:Category)<-[:IN_CATEGORY]-(i:Integer)
WITH c, i ORDER BY i.value
RETURN c.name AS Category, collect(i.value) AS Integers
ORDER BY Category;

MATCH (i:Integer)-[r:HAS_FACTOR]->(p:Prime)
WITH i, r, p ORDER BY p.value
WITH i, collect(toString(p.value) +
        CASE WHEN r.exponent > 1 THEN '^' + toString(r.exponent) ELSE '' END) AS parts
OPTIONAL MATCH (i)-[:IN_CATEGORY]->(c:Category)
WITH i, parts, collect(c.name) AS categories
RETURN i.value AS Number,
       reduce(s = head(parts), x IN tail(parts) | s + ' * ' + x) AS Factors,
       categories AS Categories
ORDER BY Number;

MATCH (i:Integer)-[:IN_CATEGORY]->(c:Category)
WITH i, collect(c.name) AS categories
WHERE size(categories) > 1
RETURN i.value AS Number, categories AS Categories
ORDER BY Number;

// Step 5: graph of five integers
MATCH (i:Integer)-[r]->(x)
WHERE i.value IN [12, 30, 49, 77, 121]
RETURN i, r, x;
