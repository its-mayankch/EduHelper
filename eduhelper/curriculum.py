"""Built-in CS courses. Lessons and questions are curated, not live AI output."""
import re
from . import demo

# Each chapter has a title, objective, lesson and five MCQs.
# Question rows: difficulty | prompt | correct answer | three distractors | explanation
COURSES = {
    "Python": [
        ("Variables and data types", "Use numbers, strings, booleans and type conversion.",
         """Python variables refer to objects; you do not declare a variable's type in advance. Integers (int), decimals (float), strings (str) and booleans (bool) are common types. input() returns a string; convert it before arithmetic.
Example:
age = int("20")
name = "Mayank"
print(name, age + 1)  # Mayank 21
Use == to compare values and = to assign a variable. // performs floor division, % gives a remainder, and ** raises a power.
Practice: convert an input temperature from Celsius to Fahrenheit.""",
         """basic|What type does input() return?|str|int|float|bool|Python input returns text, even if digits are entered.
basic|Which operator assigns a value to a variable?|=|==|!=|<=|A single equals sign assigns a value.
intermediate|What is 7 // 2 in Python?|3|3.5|4|1|Floor division rounds the quotient down.
intermediate|What does int("12") + 3 evaluate to?|15|'123'|12|TypeError|int converts the string to an integer before addition.
advanced|What is -7 // 2?|-4|-3|-3.5|4|Floor division rounds toward negative infinity."""),
        ("Control flow and loops", "Use conditionals, for loops, while loops and loop control.",
         """Use if, elif and else for decisions; indentation defines each block. A for loop iterates over an iterable. range(start, stop) excludes stop. while repeats while its condition is true. break exits the nearest loop; continue skips to its next iteration.
Example:
total = 0
for n in range(1, 5):
    if n % 2 == 0:
        total += n
print(total)  # 6
Practice: count the vowels in a string.""",
         """basic|Which keyword tests an alternative condition after if?|elif|elseif|switch|otherwise|Python uses elif for additional branches.
basic|How many iterations does range(5) produce?|5|4|6|0|It produces 0 through 4.
intermediate|What does break do inside a loop?|Exits the nearest loop|Restarts the loop|Skips only the current iteration|Exits all functions|break terminates the innermost active loop.
intermediate|What is list(range(2, 8, 2))?|[2, 4, 6]|[2, 4, 6, 8]|[2, 3, 4]|[8, 6, 4]|The stop value is excluded and step is two.
advanced|When does a Python for-loop else clause run?|When the loop ends without break|Only when break executes|Only when the iterable is empty|Before every iteration|Normal exhaustion, including an empty iterable, executes else."""),
        ("Collections and strings", "Work with lists, tuples, dictionaries, sets and slicing.",
         """Lists are ordered and mutable. Tuples are ordered and immutable containers. Dictionaries map unique hashable keys to values. Sets store distinct hashable elements. Strings are immutable sequences.
Example:
scores = {"Ana": 85, "Raj": 92}
scores["Ana"] += 5
unique = set([1, 1, 2])  # {1, 2}
print("python"[1:4])  # yth
Slicing excludes the end index. Use dict.get(key, default) for a missing key.
Practice: count word frequencies with a dictionary.""",
         """basic|Which collection maps keys to values?|dict|list|tuple|str|A dictionary associates keys with values.
basic|Which collection removes duplicate hashable values?|set|tuple|list|str|Sets contain unique elements.
intermediate|What is [10, 20, 30][-1]?|30|10|20|IndexError|Negative index -1 accesses the last element.
intermediate|What is "python"[1:4]?|yth|ytho|pyt|tho|Slicing includes index 1 and excludes index 4.
advanced|After a=[1]; b=a; b.append(2), what is a?|[1, 2]|[1]|[2]|TypeError|Both variables refer to the same mutable list."""),
        ("Functions and modules", "Define functions, return values, scope and imports.",
         """Functions package reusable behavior. Parameters receive arguments; return sends a result to the caller. Without return, a function returns None. Local variables belong to the function call. Modules group reusable definitions.
Example:
def area(width, height=1):
    return width * height
print(area(4, 3))  # 12
import math
print(math.sqrt(25))  # 5.0
Avoid mutable default arguments; use None and create containers inside the function.
Practice: write a function that returns the largest of three numbers.""",
         """basic|Which keyword defines a function?|def|func|function|define|Python function definitions use def.
basic|What is returned by a function with no return statement?|None|0|False|Empty string|Implicit return is None.
intermediate|What does import math make available?|The math module namespace|Every installed module|Only integers|A new programming language|The module's members can be accessed as math.name.
intermediate|For def f(x, y=2): return x*y, what is f(3)?|6|3|5|TypeError|y uses the default value 2.
advanced|Why avoid a list as a default function argument?|The same list can be reused across calls|Lists cannot be passed to functions|Lists are immutable|The default is always copied|Default expressions are evaluated when the function is defined."""),
        ("Files and exceptions", "Read files safely, handle errors and understand context managers.",
         """Use open() to read or write files; with automatically closes a file even when an exception occurs. try/except handles specific expected errors, and finally runs cleanup. Do not suppress unexpected exceptions without understanding them.
Example:
try:
    with open("scores.txt", encoding="utf-8") as f:
        print(f.read())
except FileNotFoundError:
    print("File is missing")
Mode 'w' truncates an existing file; 'a' appends. Practice: read numbers from a file and handle invalid numeric text.""",
         """basic|Which file mode appends content?|a|r|w|x|Append mode writes after existing content.
basic|Which block handles a matching exception?|except|else|import|def|except catches the specified exception type.
intermediate|Why use with open(...) as f?|Automatically closes the file|Automatically encrypts the file|Prevents all errors|Converts every line to an integer|The context manager releases the resource on exit.
intermediate|What exception does int("abc") raise?|ValueError|KeyError|IndexError|FileNotFoundError|The string is not a valid integer representation.
advanced|Which block normally runs whether try succeeds or raises?|finally|except|else|import|finally is executed for cleanup when leaving the try statement."""),
    ],
    "SQL": [
        ("SELECT and filtering", "Retrieve columns, filter rows and order results.",
         """SQL queries work on tables. SELECT chooses columns, FROM names the table, WHERE filters rows, and ORDER BY sorts results. NULL means missing or unknown; test it with IS NULL, not = NULL.
Example:
SELECT name, salary FROM employees
WHERE department = 'Sales' AND salary > 30000
ORDER BY salary DESC;
Use DISTINCT to remove duplicate result rows. Practice: retrieve products costing between 100 and 500.""",
         """basic|Which clause chooses the columns to return?|SELECT|WHERE|ORDER BY|GROUP BY|SELECT defines output expressions.
basic|Which clause filters individual rows?|WHERE|HAVING|ORDER BY|SELECT DISTINCT|WHERE filters before grouping.
intermediate|How do you test for missing column values?|IS NULL|= NULL|!= NULL|IS EMPTY|NULL requires IS NULL.
intermediate|Which order puts largest salaries first?|ORDER BY salary DESC|ORDER BY salary ASC|GROUP BY salary|WHERE salary DESC|DESC sorts descending.
advanced|What rows satisfy WHERE x <> 5 if x is NULL?|None for that NULL row|Every NULL row|Only rows with x=5|A syntax error|The comparison is UNKNOWN, which WHERE does not retain."""),
        ("Aggregations and grouping", "Calculate summaries with GROUP BY, HAVING and aggregate functions.",
         """COUNT(*) counts rows; COUNT(column) counts non-NULL values. SUM, AVG, MIN and MAX summarize values. GROUP BY forms groups; HAVING filters grouped results.
Example:
SELECT department, COUNT(*) AS staff, AVG(salary) AS avg_salary
FROM employees
GROUP BY department
HAVING COUNT(*) >= 5;
Practice: find customers whose total order value exceeds 1000.""",
         """basic|Which function counts all rows?|COUNT(*)|SUM(*)|AVG(*)|MAX(*)|COUNT(*) counts even rows containing NULL.
basic|Which clause groups rows by department?|GROUP BY department|ORDER BY department|HAVING department|WHERE department|GROUP BY partitions rows into groups.
intermediate|Which clause filters groups by COUNT(*) > 5?|HAVING|WHERE|ORDER BY|LIMIT|HAVING evaluates aggregated groups.
intermediate|For values 10, NULL, 20, what is AVG(column)?|15|10|30|NULL|AVG ignores NULL inputs.
advanced|What does COUNT(DISTINCT city) count?|Distinct non-NULL city values|All rows including NULL|Only duplicate cities|Characters in each city|COUNT DISTINCT excludes NULL and repeated values."""),
        ("Joins", "Combine related tables using INNER, LEFT and other joins.",
         """A join combines rows using a condition, commonly a primary-key/foreign-key relationship. INNER JOIN keeps matches. LEFT JOIN keeps all left rows, filling unmatched right columns with NULL. A many-to-many match can multiply rows.
Example:
SELECT c.name, o.id
FROM customers c LEFT JOIN orders o
ON c.id = o.customer_id;
Practice: find customers with no orders by filtering o.id IS NULL (assuming the order ID is non-null).""",
         """basic|Which join keeps only matching rows?|INNER JOIN|LEFT JOIN|FULL OUTER JOIN|CROSS JOIN|Inner joins return matched row pairs.
basic|Which join keeps every row from the left table?|LEFT JOIN|INNER JOIN|CROSS JOIN|SELF JOIN|A left outer join retains unmatched left rows.
intermediate|What is the result of CROSS JOIN on 3 and 4 rows?|12 rows|7 rows|3 rows|4 rows|Every row is paired with every other row.
intermediate|What is returned on the right side of an unmatched LEFT JOIN?|NULL values|Zeros|Empty strings|The last matching row|Outer joins extend missing columns with NULL.
advanced|Why may a LEFT JOIN with WHERE right.status='paid' lose unmatched rows?|The WHERE predicate rejects NULL-extended rows|LEFT JOIN always drops unmatched rows|SQL converts status to a number|WHERE adds extra matches|Filtering right-side values after the join can remove NULL-extended rows."""),
        ("Subqueries and CTEs", "Use nested queries and reusable query expressions.",
         """A subquery is a query nested inside another. IN checks membership; EXISTS tests whether a subquery returns any row. A common table expression (CTE) names a result for the duration of one statement.
Example:
WITH totals AS (
  SELECT customer_id, SUM(amount) AS total FROM orders GROUP BY customer_id
)
SELECT customer_id, total FROM totals WHERE total > 1000;
Practice: find employees earning more than their department's average.""",
         """basic|Which keyword introduces a common table expression?|WITH|CREATE|JOIN|UNION|WITH defines named query expressions.
basic|What does EXISTS test?|Whether a subquery returns any row|Whether every value is unique|Whether a column is numeric|Whether a table is sorted|EXISTS evaluates row existence.
intermediate|What is a correlated subquery?|A subquery referencing an outer query column|A query with ORDER BY only|A permanently stored table|A query with no FROM|Its evaluation depends on the outer row.
intermediate|Which operator combines query outputs and removes duplicates?|UNION|UNION ALL|JOIN|INTERSECT ALL|UNION removes duplicate result rows.
advanced|Why can NOT IN produce no matches when its subquery contains NULL?|Comparisons can become UNKNOWN|NULL equals every integer|NOT IN sorts values|The subquery is always empty|SQL three-valued logic can make the predicate unknown."""),
        ("Window functions and data changes", "Rank rows, update data and use transactions safely.",
         """Window functions calculate across related rows without collapsing them. ROW_NUMBER assigns sequential row numbers. RANK leaves gaps after ties; DENSE_RANK does not. UPDATE changes rows; DELETE removes rows; use WHERE carefully and transactions when supported.
Example:
SELECT name, salary,
  DENSE_RANK() OVER (ORDER BY salary DESC) AS salary_rank
FROM employees;
Practice: find the second-highest distinct salary using a CTE and DENSE_RANK.""",
         """basic|Which statement changes existing rows?|UPDATE|SELECT|CREATE|GRANT|UPDATE modifies existing row values.
basic|Which statement undoes uncommitted transaction changes?|ROLLBACK|COMMIT|SELECT|ORDER BY|Rollback reverts changes in the active transaction.
intermediate|Which window function assigns a unique sequential number within its partition?|ROW_NUMBER()|RANK()|DENSE_RANK()|SUM()|ROW_NUMBER gives each row a position.
intermediate|For scores 100,100,90, what ranks does DENSE_RANK give?|1,1,2|1,1,3|1,2,3|0,0,1|Dense ranks have no gaps after ties.
advanced|Unlike GROUP BY, what does a window SUM generally preserve?|Individual input rows|Only one row per partition|Only non-NULL rows|A new permanent table|Window calculations annotate rows instead of collapsing the partition."""),
    ],
    "Machine Learning": [
        ("ML fundamentals", "Identify supervised, unsupervised and reinforcement learning tasks.",
         """Machine learning uses data to learn patterns. Supervised learning uses labeled examples: classification predicts categories and regression predicts numeric targets. Unsupervised learning searches for structure without labels, such as clusters. Reinforcement learning learns actions from rewards.
Example: predict house price (regression), tumor class (classification), or customer segments (clustering).
Practice: identify suitable learning types for spam detection, demand forecasting and anomaly exploration.""",
         """basic|Which task predicts a continuous house price?|Regression|Classification|Clustering|Tokenization|Regression predicts numeric targets.
basic|Which type learns from labeled examples?|Supervised learning|Unsupervised learning|Random search|Database indexing|Supervised training uses known targets.
intermediate|Which task groups customers without known segment labels?|Clustering|Regression|Binary classification|Time-series forecasting only|Clustering discovers groups from features.
intermediate|What is a feature?|An input variable used by a model|Always the prediction target|A model's test score|A database password|Features represent model inputs.
advanced|Why is an identifier such as customer ID often a poor raw feature?|It may encode accidental patterns rather than transferable signals|IDs are always missing|Models cannot process numbers|It guarantees perfect generalization|Arbitrary identifiers can encourage memorization."""),
        ("Data preparation and features", "Handle missing data, encode categories, scale and avoid leakage.",
         """Start with exploratory data analysis (EDA): inspect distributions, missing values, duplicates and outliers. Split data before fitting preprocessing. Impute missing values, encode categories and scale numeric features when the model benefits. Feature engineering creates informative inputs.
Example: fit a StandardScaler on X_train, then transform X_train and X_test using the same fitted scaler.
Practice: create transaction frequency and past average amount features without using future transactions.""",
         """basic|What does EDA stand for?|Exploratory Data Analysis|Encoded Data Algorithm|Estimated Distribution Accuracy|External Database Access|EDA investigates the data before modeling.
basic|What does one-hot encoding represent?|Categories using indicator columns|Missing values using means|Features sorted by size|Labels converted into images|Each indicator represents category membership.
intermediate|Where should a scaler be fitted?|Training data only|Test data only|All data before splitting|The target column only|Fitting on training data prevents test leakage.
intermediate|Which technique can replace missing numeric values robustly against extreme values?|Median imputation|Alphabetical sorting|One-hot encoding|Label leakage|The median is less sensitive to extremes than a mean.
advanced|What is target leakage?|Using information unavailable at prediction time that reveals the target|Splitting the dataset correctly|Removing duplicate rows|Training with cross-validation|Leakage artificially inflates evaluation performance."""),
        ("Regression and classification", "Understand linear models, logistic regression, trees and nearest neighbors.",
         """Linear regression estimates numeric outcomes with a weighted combination of features. Logistic regression models class probability using a logistic function. Decision trees split data by feature conditions. K-nearest neighbors predicts using nearby training examples.
Example: logistic regression may estimate P(fraud)=0.82, then a chosen threshold converts it to a class. A decision tree can express rules such as amount > 10000.
Practice: compare when a linear model and a shallow decision tree are appropriate.""",
         """basic|Which model commonly predicts binary-class probabilities?|Logistic regression|K-means|PCA|Apriori|Logistic regression models class probability.
basic|Which model makes splits based on feature conditions?|Decision tree|Linear regression|StandardScaler|One-hot encoder|Trees branch using tests on features.
intermediate|What does increasing k in KNN usually do?|Smooths the decision boundary|Always increases overfitting|Removes all training points|Guarantees perfect test accuracy|More neighbors reduce sensitivity to individual points.
intermediate|Which transform maps logistic regression scores to probabilities?|Sigmoid|Square root|Absolute value|Sorting|The sigmoid maps real scores into (0,1).
advanced|Why can a very deep decision tree overfit?|It may memorize noise and small training subsets|It cannot model nonlinear relationships|It has no parameters|It always predicts the average|Highly complex trees can capture accidental training patterns."""),
        ("Model evaluation", "Use train/test splits, confusion matrices, precision, recall and regression metrics.",
         """Evaluate on unseen data. Precision = TP/(TP+FP); recall = TP/(TP+FN); F1 balances precision and recall using their harmonic mean. Accuracy can mislead on imbalanced data. PR-AUC is useful for rare positive classes. MAE measures mean absolute regression error.
Example: TP=8, FP=2, FN=4 gives precision 0.8 and recall 8/12, about 0.667.
Practice: explain the cost of false positives and false negatives in fraud detection.""",
         """basic|Which set estimates performance on unseen data after model selection?|Test set|Training set|Feature list|Model weights|The held-out test set estimates generalization.
basic|Which metric averages absolute prediction errors?|MAE|Accuracy|Recall|Precision|Mean absolute error measures numeric error size.
intermediate|If TP=8 and FP=2, what is precision?|0.8|0.2|0.4|1.0|Precision equals 8/(8+2).
intermediate|If TP=6 and FN=4, what is recall?|0.6|0.4|0.9|1.0|Recall equals 6/(6+4).
advanced|Why can 99% accuracy be misleading with 1% fraud?|Predicting every case as non-fraud achieves 99% accuracy|It proves optimal recall|Accuracy measures only positives|The classes must be balanced|The majority class can dominate accuracy."""),
        ("Generalization and unsupervised learning", "Recognize overfitting, validation, regularization, clustering and PCA.",
         """Overfitting means fitting training noise rather than reusable patterns; underfitting means a model is too simple. Cross-validation estimates performance during model selection. Regularization penalizes complexity. K-means groups points near centroids; PCA projects features onto orthogonal directions of high variance.
Example: compare validation scores for several tree depths, then evaluate the chosen depth once on a held-out test set.
Practice: describe why PCA should be fitted only on training features.""",
         """basic|Which method groups points around centroids?|K-means|Logistic regression|Linear regression|Label encoding|K-means alternates assignments and centroid updates.
basic|What is PCA commonly used for?|Dimensionality reduction|Target labeling|Database joins|Always increasing feature count|PCA projects data into a lower-dimensional space.
intermediate|Which technique penalizes complex model parameters?|Regularization|Data leakage|Random duplication|Test-set tuning|Regularization constrains complexity.
intermediate|Very high train accuracy but low validation accuracy suggests what?|Overfitting|Underfitting only|Perfect generalization|No need to evaluate|The model may fit training noise.
advanced|When splitting chronological transaction data, which approach avoids training on future data?|Train on earlier dates and validate on later dates|Shuffle all dates before splitting|Fit on future transactions only|Use future labels as features|Temporal validation respects prediction-time availability."""),
    ],
    "DBMS": [
        ("Database fundamentals and ER models", "Understand tables, schemas, entities, attributes and relationships.",
         """A DBMS manages structured data, queries, persistence and concurrency. Relational tables contain rows and columns; a schema describes their structure. An ER model describes entities, attributes and relationships before implementation.
Example: Customer(customer_id, name) and Order(order_id, customer_id, amount) form a one-to-many relationship.
Practice: design an ER diagram for students, courses and enrollment.""",
         """basic|What does DBMS stand for?|Database Management System|Data Binary Memory Store|Distributed Basic Model Software|Database Machine Syntax|A DBMS manages stored data and access.
basic|What is a row in a relational table commonly called?|Tuple|Attribute|Schema|Index|A tuple represents one record.
intermediate|What relationship allows one customer to have many orders?|One-to-many|One-to-one only|Zero-to-zero|Many-to-one from customer to order|A customer can relate to several order records.
intermediate|What is a database schema?|The defined structure of tables and relationships|A single query result|A row's physical address|An encryption key|Schema defines tables, columns and constraints.
advanced|How is a many-to-many student-course relationship commonly represented?|A junction table with foreign keys|One text column with every course|Removing one entity|Duplicating all student data|A junction table represents individual enrollments."""),
        ("Keys and constraints", "Use primary, candidate, foreign and composite keys.",
         """A candidate key is a minimal set of attributes uniquely identifying a row. A primary key is a chosen candidate key and must be unique and non-null. Foreign keys reference eligible keys in related tables. UNIQUE, NOT NULL and CHECK constrain values.
Example: Enrollment(student_id, course_id) can use a composite primary key; both columns can reference their respective tables.
Practice: choose keys for a library's Book and Loan tables.""",
         """basic|Which key uniquely identifies each row and cannot be NULL?|Primary key|Foreign key|Sort key|Duplicate key|The primary key enforces unique non-null identity.
basic|Which key enforces a relationship to another table?|Foreign key|Candidate key only|Text key|Random key|Foreign keys enforce referential integrity.
intermediate|What is a composite key?|A key with multiple attributes|A key stored only in memory|A key with duplicates|A key requiring no columns|A combination of attributes identifies a row.
intermediate|What distinguishes a candidate key from a superkey?|It is minimal|It may contain duplicates|It must be a foreign key|It always has one attribute|No proper subset of a candidate key is a superkey.
advanced|What does referential integrity prevent?|Non-null foreign-key values referencing nonexistent eligible keys|All duplicate values in every column|All table updates|All NULL values in all columns|Foreign-key constraints require matching referenced values."""),
        ("Normalization", "Reduce redundancy and update anomalies using 1NF, 2NF and 3NF.",
         """Normalization uses functional dependencies to organize relations. In conventional 1NF, attributes hold single values rather than repeating groups. 2NF removes partial dependencies of non-prime attributes on candidate keys. 3NF handles problematic transitive dependencies.
Example: Order(order_id, customer_id, customer_name) repeats customer_name. Split customer details into Customer(customer_id, customer_name), with Order referencing Customer.
Practice: normalize a table containing student, course and instructor details.""",
         """basic|What is a major goal of normalization?|Reduce redundancy and anomalies|Increase repeated data|Remove every foreign key|Store all data in one cell|Normalization improves dependency structure.
basic|Which normal form disallows repeating groups in the conventional relational model?|1NF|2NF only|3NF only|BCNF only|First normal form requires atomic attribute values.
intermediate|Which normal form addresses partial dependency of non-prime attributes?|2NF|1NF|4NF only|No normal form|2NF removes dependence on part of a candidate key.
intermediate|Which anomaly occurs when changing a repeated address requires many updates?|Update anomaly|Read isolation|Deadlock|Index seek|Redundant facts can become inconsistent.
advanced|In BCNF, every nontrivial functional dependency X → Y requires X to be what?|A superkey|A foreign key|A non-prime attribute|A nullable column|BCNF requires determinants of nontrivial dependencies to be superkeys."""),
        ("Transactions and concurrency", "Understand ACID properties, isolation and concurrency anomalies.",
         """A transaction is a logical unit of work. Atomicity means all or nothing; consistency preserves defined constraints; isolation controls interactions between concurrent transactions; durability protects committed changes. Concurrency anomalies include dirty reads, non-repeatable reads and phantoms.
Example: transferring money requires debiting one account and crediting another within a transaction.
Practice: explain what should happen if the second update fails.""",
         """basic|Which ACID property means all or nothing?|Atomicity|Consistency|Isolation|Durability|All transaction operations commit together or are rolled back.
basic|Which property preserves committed changes after a crash?|Durability|Isolation|Atomicity|Normalization|Durability makes committed effects persistent.
intermediate|What is a dirty read?|Reading another transaction's uncommitted changes|Reading from an index|Reading an old backup|Reading a NULL value|Uncommitted data might later be rolled back.
intermediate|What is a deadlock?|Transactions wait cyclically for resources held by each other|All transactions finish instantly|A table has no rows|An index is sorted|Cyclic resource waits prevent progress.
advanced|What does serializable isolation aim to guarantee?|An outcome equivalent to some serial execution|Every query runs without waiting|All transactions use the same lock order|No constraints are enforced|Serializable execution preserves serial-equivalent behavior."""),
        ("Indexes and query processing", "Understand B-tree indexes, query plans and trade-offs.",
         """Indexes help locate rows without scanning an entire table. B-tree indexes support many equality and range queries. Indexes need storage and maintenance when data changes. A query optimizer chooses access paths and join strategies.
Example: an index on orders(customer_id) may accelerate retrieving a customer's orders. EXPLAIN shows the plan in many DBMSs.
Practice: decide whether to index a column used often in selective filters.""",
         """basic|What is the main purpose of a database index?|Speed up suitable data lookups|Duplicate every record for display|Prevent all deadlocks|Replace all tables|Indexes provide alternative access paths.
basic|Which command commonly inspects a query plan?|EXPLAIN|COMMIT|DELETE|GRANT|EXPLAIN describes planned or actual execution depending on the DBMS.
intermediate|Which index structure commonly supports range queries?|B-tree|Unordered hash table only|Stack|FIFO queue|Ordered tree keys support range traversal.
intermediate|What is a cost of adding indexes?|Extra storage and write maintenance|Every read becomes slower|Data can no longer be updated|Foreign keys are disabled|Index entries must be maintained on writes.
advanced|Why might the optimizer choose a full table scan despite an index?|A large fraction of rows is needed|An index always causes a syntax error|Tables with indexes cannot be scanned|Every index is unique|Scanning may cost less than many random lookups."""),
    ],
    "OOP": [
        ("Classes and objects", "Understand classes, instances, state and behavior.",
         """A class defines a type and the behaviors its instances can have. An object is an instance with its own identity and state. Methods operate on instances; in Python, self refers to the current instance.
Example:
class Student:
    def __init__(self, name):
        self.name = name
    def greet(self):
        return "Hello " + self.name
s = Student("Mayank")
Practice: create a BankAccount class with a balance and deposit method.""",
         """basic|What is an object?|An instance of a class|Only a method name|A loop condition|A database index|An instance has identity, state and behavior.
basic|What does self usually represent in a Python instance method?|The current instance|The parent module|The return type|The next instance|self receives the instance on which the method was called.
intermediate|What is the main role of Python __init__?|Initialize an already created instance|Destroy the class|Import a module|Allocate all global variables|__init__ establishes instance state.
intermediate|Two Student instances normally have what?|Distinct identities|Always identical attribute values|The same memory identity|No attributes|Each constructed instance has its own identity.
advanced|When is a mutable class attribute shared?|When instances access the same class-level object without overriding it|Only when a method returns None|Only when the class has one instance|Never|Mutating a shared class-level list can affect multiple instances."""),
        ("Encapsulation and abstraction", "Protect invariants and expose useful interfaces.",
         """Encapsulation groups state and operations while restricting how callers change internal state. Abstraction exposes essential behavior while hiding implementation details. In Python, a leading underscore conventionally marks a non-public member; it is not strict access control.
Example: account.deposit(amount) validates a positive amount rather than exposing unrestricted balance mutations.
Practice: design a temperature class that validates its values through a method or property.""",
         """basic|Which principle groups state with operations and controls access?|Encapsulation|Recursion|Sorting|Normalization|Encapsulation manages an object's state and interface.
basic|Which principle hides implementation details behind essential behavior?|Abstraction|Iteration|Overfitting|Indexing|Abstraction focuses on what a component does.
intermediate|Why use a deposit method instead of unrestricted balance changes?|To enforce account invariants|To make every attribute global|To disable all state changes|To remove the need for validation|A method can validate input and maintain valid state.
intermediate|What does a single leading underscore usually mean in Python?|Non-public by convention|Strictly inaccessible to all callers|A required constructor|A static type annotation|Python uses a convention rather than enforced privacy here.
advanced|What is an invariant in object design?|A condition intended to hold for valid object states|A variable that is always global|An inherited constructor only|A loop that never terminates|Methods should preserve the object's required conditions."""),
        ("Inheritance and composition", "Model is-a and has-a relationships.",
         """Inheritance allows a subclass to extend or specialize a base class. Composition builds an object from collaborating parts. Prefer inheritance for a genuine substitutable is-a relationship and composition for has-a relationships.
Example:
class Animal:
    def speak(self): return "sound"
class Dog(Animal):
    def speak(self): return "woof"
A Car has an Engine; it is not an Engine.
Practice: model a library and its collection of books.""",
         """basic|Which relationship does inheritance normally model?|Is-a|Has-a only|Equals-a always|Stored-in|A subtype should be usable as its base type.
basic|Which relationship commonly uses composition?|Has-a|Is-a only|Same identity|No dependency|An object contains or delegates to another object.
intermediate|What does super() help access in Python?|Methods along the method resolution order|Global variables only|The last created object|The database schema|super delegates to the next implementation in the MRO.
intermediate|Which design is usually best for a Car using an Engine?|Composition|Car inherits Engine|Engine inherits Car|Both share an identity|A car has an engine rather than being an engine.
advanced|What is a key risk of deep inheritance hierarchies?|Tight coupling and fragile behavior changes|All methods become private|Objects cannot hold attributes|Every method becomes faster|Subclass behavior may depend heavily on base implementation details."""),
        ("Polymorphism and overriding", "Use common interfaces with different implementations.",
         """Polymorphism lets code use a common interface with different underlying implementations. Overriding replaces an inherited method in a subclass. Python also supports duck typing: code can operate on an object that provides the required behavior without requiring a specific inheritance chain.
Example: call shape.area() for a Circle or Rectangle; each computes its own area.
Practice: design different Payment classes with a common pay(amount) operation.""",
         """basic|What does polymorphism allow?|Different implementations of a common operation|Every object to share the same state|Only one implementation per program|All methods to be static|Callers can use a common interface.
basic|What is method overriding?|A subclass supplies its own inherited method implementation|Deleting every base-class method|Declaring a global variable|Calling the same method twice|Overriding specializes inherited behavior.
intermediate|What is duck typing concerned with?|Supported behavior rather than exact declared type|Only inheritance depth|Only memory usage|Database keys|Code uses the operations an object provides.
intermediate|If Dog overrides Animal.speak(), what does Dog().speak() use?|Dog's implementation|Always Animal's implementation|Neither method|A random implementation|Method lookup finds the subclass override first.
advanced|How does Python typically handle two def statements of the same name in one class body?|The later definition replaces the earlier binding|Dispatches by parameter type automatically|Creates two separate classes|Raises a syntax error in every case|Python binds the name again rather than providing signature-based overloading by default."""),
        ("Object design principles", "Understand responsibility, substitution and dependency management.",
         """Good object design uses small focused responsibilities, clear interfaces and low coupling. The single-responsibility principle asks for a focused reason to change. Liskov substitution means a subtype should honor the expectations of the base type. Dependency inversion favors abstractions over hard-coded concrete details.
Example: an OrderService can receive a payment processor instead of creating a specific provider internally.
Practice: design a notification sender supporting email and SMS with interchangeable implementations.""",
         """basic|What is a common goal of low coupling?|Reduce dependencies between components|Force every class into one file|Remove all interfaces|Increase duplicated code|Low coupling keeps changes localized.
basic|Which principle favors one focused reason for a class to change?|Single responsibility|Global inheritance|Random dispatch|Database normalization only|A focused class is easier to maintain.
intermediate|What does dependency injection provide?|Dependencies from outside an object|Automatic sorting of objects|Required inheritance for all classes|Unrestricted global state|Injecting dependencies enables substitution and tests.
intermediate|What should a subtype preserve under Liskov substitution?|The base type's behavioral contract|The exact same source code|All private implementation details|The same object identity|Callers of the base type should remain correct with the subtype.
advanced|Why program against an interface for payment processors?|Implementations can be substituted without changing clients|It guarantees zero bugs|It prohibits testing|It eliminates every dependency|The client depends on a stable contract rather than one provider."""),
    ],
}

DSA_LESSONS = {
    "Arrays": "Arrays support indexed access in O(1). Linear scanning is O(n); binary search needs sorted data and takes O(log n). Sliding windows reuse information across neighboring subarrays.\nExample: for [2, 4, 1, 7], the sums of length-two windows are 6, 5 and 8.\nPractice: find the maximum sum of a window of size k.",
    "Linked lists": "Each node stores a value and a link to the next node. Indexed access takes O(n), but insertion after a known node is O(1). Fast and slow pointers can detect cycles.\nExample: A → B → C; to insert X after A, set X.next to B and A.next to X.\nPractice: reverse a singly linked list.",
    "Stacks and queues": "A stack uses last-in-first-out; a queue uses first-in-first-out. Stacks help match brackets and implement DFS; queues support BFS.\nExample: push 1 then 2; a stack pops 2, while a queue removes 1.\nPractice: check balanced parentheses using a stack.",
    "Trees": "A tree is a connected acyclic structure. Binary trees have at most two children per node. Binary search trees maintain key ordering; inorder traversal yields nondecreasing keys. Balanced trees keep logarithmic height.\nExample: root 4 with children 2 and 6 yields inorder [2,4,6].\nPractice: compute the height of a binary tree recursively.",
    "Graphs": "Graphs contain vertices and edges. Adjacency lists save space for sparse graphs. BFS visits by distance in unweighted graphs; DFS explores deeply. Dijkstra finds shortest paths with nonnegative edge weights.\nExample: edges A–B, A–C, B–D; BFS from A visits A, B, C, D with alphabetical neighbors.\nPractice: find connected components using DFS.",
    "Dynamic programming": "DP solves overlapping subproblems and combines their results. Define a state, recurrence, base case and evaluation order. Memoization caches recursive calls; tabulation fills states iteratively.\nExample: ways(n)=ways(n-1)+ways(n-2) for stairs with one- or two-step moves, ways(0)=ways(1)=1.\nPractice: solve 0/1 knapsack using capacity as a state.",
}

ALIASES = {
    "Python": ("python", "python programming", "python basics"),
    "SQL": ("sql", "mysql", "structured query language", "sql basics"),
    "Machine Learning": ("ml", "machine learning", "machine learning basics", "ml basics"),
    "DBMS": ("dbms", "database management system", "database management systems", "dbms basics", "databases"),
    "OOP": ("oop", "oops", "object oriented programming", "object oriented programming concepts", "oop basics", "oops basics"),
    demo.TOPIC: ("dsa", "data structures and algorithms", "data structures algorithms", "data structures", "algorithms", "dsa basics"),
}
def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.casefold()))

def subject_key(name):
    value = normalize(name)
    return next((key for key, aliases in ALIASES.items() if value in aliases), None)

def subjects():
    return list(ALIASES)

def chapters(name):
    key = subject_key(name)
    if key == demo.TOPIC:
        return [(t, d, DSA_LESSONS[t], "") for t, d in demo.ROADMAP]
    return COURSES.get(key, [])

def chapter_match(name, text):
    """Require a chapter name or a meaningful word from it, not generic request words."""
    value = normalize(text)
    tokens = set(value.split())
    stop = {"and", "the", "of", "a", "an", "me", "my", "at", "with", "use", "current", "level", "example", "teach", "explain", "learn", "basic", "basics", "fundamentals"}
    aliases = {
        "Variables and data types": "variables types conversion operators",
        "Control flow and loops": "loop loops conditional conditionals if else for while",
        "Collections and strings": "list lists tuple tuples dictionary dictionaries set sets string strings slicing",
        "Functions and modules": "function functions module modules scope import",
        "Files and exceptions": "file files exception exceptions error handling",
        "ML fundamentals": "supervised unsupervised reinforcement learning",
        "Data preparation and features": "eda preprocessing feature engineering scaling encoding leakage",
        "Regression and classification": "regression classification knn decision tree logistic linear",
        "Model evaluation": "precision recall accuracy f1 confusion matrix metrics evaluation",
        "Generalization and unsupervised learning": "overfitting underfitting regularization pca clustering kmeans validation",
        "Database fundamentals and ER models": "er entity entities schema relationship",
        "Keys and constraints": "key keys primary foreign candidate constraints",
        "Normalization": "normalization normalisation 1nf 2nf 3nf bcnf",
        "Transactions and concurrency": "transaction transactions acid concurrency isolation deadlock",
        "Indexes and query processing": "index indexes indexing query optimizer",
        "SELECT and filtering": "select where filtering order by null distinct",
        "Aggregations and grouping": "aggregation aggregate aggregates group by having count sum avg",
        "Joins": "join joins inner left right outer",
        "Subqueries and CTEs": "subquery subqueries cte ctes exists union",
        "Window functions and data changes": "window rank dense_rank row_number update delete rollback",
        "Classes and objects": "class classes object objects constructor instance",
        "Encapsulation and abstraction": "encapsulation abstraction",
        "Inheritance and composition": "inheritance composition super",
        "Polymorphism and overriding": "polymorphism overriding overloading duck typing",
        "Object design principles": "solid responsibility dependency substitution",
        "Arrays": "array arrays binary search sliding window",
        "Linked lists": "linked list linked lists",
        "Stacks and queues": "stack stacks queue queues parentheses",
        "Trees": "tree trees bst avl traversal",
        "Graphs": "graph graphs bfs dfs dijkstra topological",
        "Dynamic programming": "dp dynamic programming memoization knapsack",
    }
    scored = []
    for chapter in chapters(name):
        title = normalize(chapter[0])
        if title == value or re.search(r"\b" + re.escape(title) + r"\b", value):
            return chapter
        words = set(normalize(aliases.get(chapter[0], title)).split()) - stop
        score = len(tokens & words)
        if score:
            scored.append((score, chapter))
    scored.sort(key=lambda x: x[0], reverse=True)
    if scored and (len(scored) == 1 or scored[0][0] > scored[1][0]):
        return scored[0][1]
    return None

def quiz(name, count, focus=""):
    key = subject_key(name)
    chapter = chapter_match(name, focus) if focus.strip() else None
    if focus.strip() and not chapter:
        raise ValueError("Choose a chapter from the built-in roadmap, or enable live AI for a custom topic.")
    if key == demo.TOPIC:
        return demo.demo_questions(count, chapter[0] if chapter else None)
    groups = []
    for topic, _, _, data in ([chapter] if chapter else chapters(name)):
        questions = []
        for i, line in enumerate(data.splitlines()):
            difficulty, prompt, correct, wrong1, wrong2, wrong3, explanation = line.split("|")
            options = [correct, wrong1, wrong2, wrong3]
            # Rotate correct answer positions across the bank.
            shift = (i + len(topic)) % 4
            options = options[shift:] + options[:shift]
            questions.append(dict(topic=topic, difficulty=difficulty, question=prompt,
                                  options=options, answer=(-shift) % 4, explanation=explanation))
        groups.append(questions)
    # Interleave chapters and pick difficulty bands rather than taking the first chapter.
    order = [0, 2, 4, 1, 3]
    chosen = [group[i] for i in order for group in groups][:count]
    return sorted(chosen, key=lambda q: ("basic", "intermediate", "advanced").index(q["difficulty"]))

def lesson(name, message):
    chapter = chapter_match(name, message)
    if chapter:
        return f"{chapter[0]}\n\n{chapter[2]}\n\nThis is a built-in lesson. Try the chapter's Practice quiz to check your understanding."
    titles = "\n".join("- " + item[0] for item in chapters(name))
    return "I can show prepared lessons for these chapters without a model API key:\n\n" + titles + "\n\nChoose a chapter from the roadmap or ask for one by name. Open-ended questions and adaptive follow-up teaching need live AI."

RESOURCE_LINKS = {
    "Python": [
        ("Python Tutorial", "https://docs.python.org/3/tutorial/", "Official introduction to Python.", "Website"),
        ("Python for Everybody", "https://www.py4e.com/", "Beginner exercises and course materials.", "Course"),
        ("Python Tutor", "https://pythontutor.com/", "Visualize code execution.", "Tool"),
    ],
    "SQL": [
        ("SQLBolt", "https://sqlbolt.com/", "Interactive SQL lessons and exercises.", "Tool"),
        ("PostgreSQL tutorial", "https://www.postgresql.org/docs/current/tutorial.html", "Relational concepts and SQL examples.", "Website"),
        ("MySQL manual", "https://dev.mysql.com/doc/", "MySQL reference and language documentation.", "Website"),
    ],
    "Machine Learning": [
        ("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course", "Foundational ML concepts and exercises.", "Course"),
        ("scikit-learn tutorials", "https://scikit-learn.org/stable/tutorial/index.html", "Hands-on examples with Python ML.", "Website"),
        ("Kaggle Learn", "https://www.kaggle.com/learn", "Practical ML and data preparation exercises.", "Course"),
    ],
    "DBMS": [
        ("CMU Database Systems", "https://15445.courses.cs.cmu.edu/", "Database systems lectures and course materials.", "Course"),
        ("Database Design, 2nd Edition", "https://opentextbc.ca/dbdesign01/", "Open textbook on relational design and normalization.", "Website"),
        ("SQLite documentation", "https://sqlite.org/docs.html", "Relational database documentation.", "Website"),
    ],
    "OOP": [
        ("Python classes", "https://docs.python.org/3/tutorial/classes.html", "Classes, inheritance and object behavior.", "Website"),
        ("Refactoring Guru", "https://refactoring.guru/design-patterns", "Object-oriented design patterns and examples.", "Website"),
        ("Java learning portal", "https://dev.java/learn/", "Object-oriented programming in Java.", "Website"),
    ],
}

def resources(name):
    key = subject_key(name)
    if key == demo.TOPIC:
        return demo.RESOURCES
    return [dict(title=t, url=u, description=d, type=kind) for t, u, d, kind in RESOURCE_LINKS.get(key, [])]
