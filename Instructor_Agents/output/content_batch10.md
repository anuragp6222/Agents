
═══════════════════════════════════════════════════
TOPIC 46: Cucumber — Hooks, Tags, and Runner/Options
═══════════════════════════════════════════════════

## What Is It?
**Hooks** are Java methods that run automatically before or after every Cucumber scenario (or every step). They live in a separate class annotated with `@Before` and `@After` from Cucumber's library. **Tags** are labels you attach to Feature files or individual Scenarios using `@tagname` syntax. They let you filter which scenarios run at any given time. The **Runner class** is a regular JUnit or TestNG class annotated with `@CucumberOptions` — it is the single entry point that ties your feature files, step definitions, plugins, and tag filters together and launches the entire Cucumber test suite.

## Why Does It Exist? (The Problem It Solves)
Without hooks, every step definition class would need boilerplate at the top and bottom — open the browser, close the browser, take a screenshot on failure. You would write that code in hundreds of places. Hooks centralise that setup/teardown in one place. Without tags, you would have no way to run "only the smoke tests" or "only the regression suite." The Runner class solves the configuration problem: rather than command-line arguments scattered across CI scripts, all test configuration lives in one versioned Java file.

## Where Most People Get Confused
- **Cucumber `@Before` vs TestNG `@BeforeMethod`** — They look identical but come from different packages. Cucumber's `@Before` is `io.cucumber.java.Before`; importing the wrong one causes the hook to be silently ignored.
- **Hook order when multiple hooks exist** — You control execution order with `@Before(order = 1)`. Lower numbers run first for `@Before`, but higher numbers run first for `@After`. This reversal surprises almost everyone.
- **Tags are additive by default** — `@CucumberOptions(tags = "@smoke and @regression")` runs scenarios tagged with BOTH. The boolean operators are written in plain English: `and`, `or`, `not`.
- **The Runner class does not contain any test logic** — It is a configuration class only.
- **`@CucumberOptions(glue = "...")` must point to the Java package of your step definitions**, not the file system path.
- **Hooks with tag filters** — `@Before("@smoke")` runs ONLY before scenarios tagged `@smoke`.

## Mental Model / Analogy
Think of a theatrical production. The **stage manager** (Hooks) sets up the stage before the show starts and strikes it down afterward — lights on, props in place, curtain up. **Tags** are like the show's genre labels — "Drama", "Comedy", "Matinee" — that let the director say "today we are only running Matinee shows." The **Runner** is the official programme booklet that tells everyone: which theatre (feature files path), who's in the cast (step definitions package), which genre to perform tonight (tags), and which reporting company is filming it (plugins).

## Core Mechanics (How It Actually Works)

**Hook execution sequence for one scenario:**
```
@Before (order=1) -> @Before (order=2) -> [Scenario Steps] -> @After (order=2) -> @After (order=1)
```

**Tag expression rules (Cucumber 6+):**

| Expression | Meaning |
|---|---|
| `@smoke` | Run scenarios tagged @smoke |
| `@smoke and @login` | Tagged with BOTH |
| `@smoke or @regression` | Tagged with EITHER |
| `not @wip` | NOT tagged @wip |
| `@smoke and not @wip` | Smoke tests that are not work-in-progress |

**`@CucumberOptions` key parameters:**

| Parameter | Purpose |
|---|---|
| `features` | Path to .feature files |
| `glue` | Package(s) containing step definitions and hooks |
| `tags` | Tag filter expression |
| `plugin` | Reporting plugins (pretty, html, json, extent) |
| `monochrome` | Clean up console output (true/false) |
| `dryRun` | Check that all steps are defined without running them |

## Syntax / API Reference

```java
// Hook class
import io.cucumber.java.Before;
import io.cucumber.java.After;
import io.cucumber.java.Scenario;

public class Hooks {

    @Before(order = 1)
    public void globalSetup() {
        DriverManager.setDriver(new ChromeDriver());
        DriverManager.getDriver().manage().window().maximize();
    }

    @Before(value = "@smoke", order = 2)
    public void smokeSetup() {
        System.out.println("Smoke-specific setup");
    }

    @After(order = 1)
    public void globalTeardown(Scenario scenario) {
        if (scenario.isFailed()) {
            byte[] screenshot = ((TakesScreenshot) DriverManager.getDriver())
                .getScreenshotAs(OutputType.BYTES);
            scenario.attach(screenshot, "image/png", "failure-screenshot");
        }
        DriverManager.getDriver().quit();
    }
}

// Runner class
import io.cucumber.junit.Cucumber;
import io.cucumber.junit.CucumberOptions;
import org.junit.runner.RunWith;

@RunWith(Cucumber.class)
@CucumberOptions(
    features   = "src/test/resources/features",
    glue       = "com.example.stepdefs",
    tags       = "@smoke and not @wip",
    plugin     = {
        "pretty",
        "html:target/cucumber-reports/report.html",
        "json:target/cucumber-reports/report.json"
    },
    monochrome = true,
    dryRun     = false
)
public class TestRunner {
    // Empty — configuration only
}
```

## Real-World Implementation Examples

**Example 1 — WebDriver lifecycle managed entirely by Hooks**

```java
public class Hooks {

    @Before(order = 1)
    public void launchBrowser(Scenario scenario) {
        String browser = System.getProperty("browser", "chrome");
        if (browser.equalsIgnoreCase("firefox")) {
            DriverManager.setDriver(new FirefoxDriver());
        } else {
            DriverManager.setDriver(new ChromeDriver());
        }
        DriverManager.getDriver().manage().window().maximize();
        System.out.println("[Hook] Browser started for: " + scenario.getName());
    }

    @After(order = 1)
    public void tearDown(Scenario scenario) {
        if (scenario.isFailed()) {
            TakesScreenshot ts = (TakesScreenshot) DriverManager.getDriver();
            byte[] src = ts.getScreenshotAs(OutputType.BYTES);
            scenario.attach(src, "image/png", "Failed screenshot");
        }
        DriverManager.getDriver().quit();
        System.out.println("[Hook] Browser closed for: " + scenario.getName());
    }
}
```

This means no test class ever calls `driver.quit()` — it is guaranteed to happen after every scenario regardless of pass or fail.

**Example 2 — Tag-based smoke test Runner for CI gate**

```gherkin
@smoke @login
Scenario: Valid login redirects to dashboard
  Given the user is on the login page
  When they enter valid credentials
  Then they should see the dashboard

@regression
Scenario: Login with wrong password shows error
  Given the user is on the login page
  When they enter invalid credentials
  Then an error message is displayed
```

```java
@RunWith(Cucumber.class)
@CucumberOptions(
    features   = "src/test/resources/features",
    glue       = "com.example.stepdefs",
    tags       = "@smoke",
    plugin     = {"pretty", "html:target/smoke-report.html"},
    monochrome = true
)
public class SmokeRunner {
    // Runs in < 2 minutes — used as pre-deployment gate in Jenkins
}
```

The `@regression` scenario is skipped entirely. Jenkins calls `mvn test -Dtest=SmokeRunner` after every merge to main.

## Where Is This Used in Production?
- Every professional Cucumber framework uses a Hooks class to manage WebDriver lifecycle.
- Extent Reports and Allure Reports hook into Cucumber via `@After` to attach screenshots and metadata.
- CI pipelines use tag-filtered runners: `SmokeRunner` for pre-deployment, `RegressionRunner` for nightly builds.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Wrong import for `@Before`**
```java
// WRONG — TestNG annotation, Cucumber ignores it silently
import org.testng.annotations.BeforeMethod;

// CORRECT
import io.cucumber.java.Before;
```

**Mistake 2 — `glue` is a Java package, not a file path**
```java
// WRONG
glue = "src/test/java/com/example/stepdefs"

// CORRECT
glue = "com.example.stepdefs"
```

**Mistake 3 — Opening browser in step definition instead of Hook**
```java
// WRONG — no teardown guarantee
@Given("the user is on the login page")
public void userOnLoginPage() {
    driver = new ChromeDriver();
    driver.get("https://app.com/login");
}

// CORRECT — browser managed in Hook
@Before
public void setup() { DriverManager.setDriver(new ChromeDriver()); }
```

**Mistake 4 — Leaving `dryRun = true` in the Runner**

`dryRun = true` checks step bindings but does NOT run tests. Leaving it `true` in CI means no tests ever execute — the build always passes, giving a false green.

## How This Connects to Other Topics
Hooks connect directly to **Cucumber Background** — Background provides Gherkin-level setup, while Hooks provide Java-level setup. Tags connect to **TestNG Groups** — both solve selective test execution in different frameworks. The Runner's `plugin` parameter connects to Extent Reports and Allure.

## Quick-Reference Cheat Sheet

| Concept | Key Point |
|---|---|
| `@Before` | Runs before every scenario (or tagged subset) |
| `@After` | Runs after every scenario; receives `Scenario` object |
| `order` attribute | Lower = runs first for `@Before`; reversed for `@After` |
| Tag filter `and` | Scenario must have BOTH tags |
| Tag filter `or` | Scenario must have EITHER tag |
| Tag filter `not` | Scenario must NOT have that tag |
| `features` | Path to .feature files |
| `glue` | Java package name(s) for steps + hooks |
| `dryRun = true` | Validates step bindings without executing tests |
| `monochrome = true` | Removes ANSI color codes from console output |


═══════════════════════════════════════════════════
TOPIC 47: Java 8 Streams — Coding Programs
═══════════════════════════════════════════════════

## What Is It?
This topic moves from explaining what Streams are to actually writing them. A **Java 8 Stream** is a pipeline: you start with a data source (usually a `List` or array), chain one or more transformation operations, and close the pipeline with a terminal operation that produces a result. The focus here is practical: given a list of numbers, strings, or objects, write the Stream expression that solves the problem.

## Why Does It Exist? (The Problem It Solves)
Loops accumulate mutation. You declare variables, modify them inside loops, and it becomes hard to read what the end result is. Streams replace mutable loop variables with immutable data transformations chained together. The code reads like a sentence: "give me all employees whose salary is above 50k, sorted by name, as a list."

## Where Most People Get Confused
- **A Stream can only be consumed once.** After you call a terminal operation, the stream is closed. Trying to use it again throws `IllegalStateException`.
- **`map` transforms each element; `filter` removes elements.** Beginners often use one when they mean the other.
- **`flatMap` vs `map`** — `map` produces `Stream<Stream<T>>` when your mapping function returns a collection. `flatMap` flattens it to `Stream<T>`.
- **`collect(Collectors.toList())` is needed to get a `List` back.** `map` and `filter` return a `Stream`, not a `List`.
- **`reduce` is for aggregation, not transformation.** It collapses all elements into a single value.
- **`distinct()`, `sorted()`, `limit()`** are stateful intermediate ops that may buffer all elements before passing them downstream.

## Mental Model / Analogy
A Stream pipeline is an airport conveyor belt with workstations. The luggage (data) enters on the belt (source). Each workstation either relabels a bag (`map`), removes it (`filter`), or splits it (`flatMap`). At the end, a worker packages everything into a box (`collect`) or counts the bags (`count`). Once a bag passes a workstation, it cannot go back.

## Core Mechanics (How It Actually Works)

Stream pipeline evaluation is **lazy**. Intermediate operations do not execute until a terminal operation is called. Java pulls elements one-by-one through the entire chain — `filter -> map -> collect` processes element 1 through filter, then (if it passes) through map, then hands it to collect. This is efficient for large data.

| Category | Methods |
|---|---|
| Filtering | `filter(Predicate)` |
| Transforming | `map(Function)`, `flatMap(Function)` |
| Sorting/Deduplication | `sorted()`, `sorted(Comparator)`, `distinct()` |
| Slicing | `limit(n)`, `skip(n)` |
| Terminal — collection | `collect(Collectors.toList/toSet/toMap/groupingBy/joining)` |
| Terminal — aggregation | `count()`, `sum()`, `min()`, `max()`, `reduce()` |
| Terminal — matching | `anyMatch()`, `allMatch()`, `noneMatch()` |
| Terminal — finding | `findFirst()`, `findAny()` — returns `Optional` |

## Syntax / API Reference

```java
List<String> result = list.stream()
    .filter(s -> s.startsWith("A"))
    .map(String::toUpperCase)
    .sorted()
    .collect(Collectors.toList());
```

## Real-World Implementation Examples

**Example 1 — 10 classic programs on a list of integers**

```java
import java.util.*;
import java.util.stream.*;

public class StreamCodingPrograms {

    public static void main(String[] args) {

        List<Integer> numbers = Arrays.asList(5, 3, 8, 1, 9, 2, 7, 4, 6, 10, 3, 8);

        // 1. Find all even numbers
        List<Integer> evens = numbers.stream()
            .filter(n -> n % 2 == 0)
            .collect(Collectors.toList());
        System.out.println("Evens: " + evens);

        // 2. Square each number
        List<Integer> squares = numbers.stream()
            .map(n -> n * n)
            .collect(Collectors.toList());

        // 3. Sum of all elements
        int sum = numbers.stream()
            .reduce(0, Integer::sum);
        System.out.println("Sum: " + sum);

        // 4. Find the maximum
        Optional<Integer> max = numbers.stream().max(Integer::compareTo);
        max.ifPresent(m -> System.out.println("Max: " + m));

        // 5. Remove duplicates and sort
        List<Integer> uniqueSorted = numbers.stream()
            .distinct()
            .sorted()
            .collect(Collectors.toList());

        // 6. Count elements greater than 5
        long countAbove5 = numbers.stream()
            .filter(n -> n > 5)
            .count();
        System.out.println("Count > 5: " + countAbove5);

        // 7. First element greater than 6
        Optional<Integer> firstOver6 = numbers.stream()
            .filter(n -> n > 6)
            .findFirst();
        System.out.println("First > 6: " + firstOver6.orElse(-1));

        // 8. Check if any number is divisible by 7
        boolean hasDivisibleBy7 = numbers.stream()
            .anyMatch(n -> n % 7 == 0);
        System.out.println("Any divisible by 7: " + hasDivisibleBy7);

        // 9. Average of all numbers
        OptionalDouble avg = numbers.stream()
            .mapToInt(Integer::intValue)
            .average();
        System.out.printf("Average: %.2f%n", avg.getAsDouble());

        // 10. Sort in descending order
        List<Integer> descending = numbers.stream()
            .sorted(Comparator.reverseOrder())
            .collect(Collectors.toList());
        System.out.println("Descending: " + descending);
    }
}
```

**Example 2 — Stream programs on Strings and objects**

```java
import java.util.*;
import java.util.stream.*;

public class StreamStringAndObjectPrograms {

    static class Employee {
        String name; String dept; double salary;
        Employee(String name, String dept, double salary) {
            this.name = name; this.dept = dept; this.salary = salary;
        }
        public String getName()   { return name; }
        public String getDept()   { return dept; }
        public double getSalary() { return salary; }
    }

    public static void main(String[] args) {

        List<String> names = Arrays.asList("Alice", "Bob", "Anna", "Charlie", "Brian", "Alice");

        // 1. Names starting with 'A', uppercase, distinct, sorted
        List<String> aNames = names.stream()
            .filter(n -> n.startsWith("A"))
            .map(String::toUpperCase)
            .distinct()
            .sorted()
            .collect(Collectors.toList());
        System.out.println("A names: " + aNames);

        // 2. Join names with comma separator
        String joined = names.stream()
            .distinct()
            .collect(Collectors.joining(", "));

        // 3. Find longest name
        Optional<String> longest = names.stream()
            .max(Comparator.comparingInt(String::length));
        System.out.println("Longest: " + longest.orElse("none"));

        List<Employee> employees = Arrays.asList(
            new Employee("Alice",  "Engineering", 90000),
            new Employee("Bob",    "Marketing",   55000),
            new Employee("Carol",  "Engineering", 120000),
            new Employee("Dave",   "Marketing",   48000),
            new Employee("Eve",    "Engineering", 85000)
        );

        // 4. Names of Engineering employees, sorted
        List<String> engNames = employees.stream()
            .filter(e -> e.getDept().equals("Engineering"))
            .map(Employee::getName)
            .sorted()
            .collect(Collectors.toList());

        // 5. Average salary per department
        Map<String, Double> avgByDept = employees.stream()
            .collect(Collectors.groupingBy(
                Employee::getDept,
                Collectors.averagingDouble(Employee::getSalary)
            ));
        System.out.println("Avg by dept: " + avgByDept);

        // 6. Highest paid employee
        employees.stream()
            .max(Comparator.comparingDouble(Employee::getSalary))
            .ifPresent(e -> System.out.println("Highest paid: " + e.getName()));

        // 7. Total salary bill
        double totalSalary = employees.stream()
            .mapToDouble(Employee::getSalary)
            .sum();
        System.out.println("Total salary: " + totalSalary);

        // 8. Group employees by department
        Map<String, List<Employee>> byDept = employees.stream()
            .collect(Collectors.groupingBy(Employee::getDept));
    }
}
```

## Where Is This Used in Production?
- Spring Data repositories return `List<Entity>` objects that are immediately streamed for filtering and projection before returning DTOs.
- Log analysis pipelines use `Files.lines(path).stream().filter(...).collect(...)`.
- Reporting dashboards use `Collectors.groupingBy` to aggregate records by date, region, or status.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Consuming a Stream twice**
```java
Stream<Integer> s = list.stream().filter(n -> n > 5);
long count = s.count();                              // OK
List<Integer> result = s.collect(Collectors.toList()); // THROWS IllegalStateException

// CORRECT — recreate the stream
long count2  = list.stream().filter(n -> n > 5).count();
List<Integer> result2 = list.stream().filter(n -> n > 5).collect(Collectors.toList());
```

**Mistake 2 — Forgetting `mapToInt` for numerical aggregation**
```java
// WRONG — Stream<Integer> has no .sum()
list.stream().map(n -> n * 2).sum(); // compile error

// CORRECT
list.stream().mapToInt(n -> n * 2).sum();
```

**Mistake 3 — Modifying the source list inside a Stream**
```java
// WRONG — ConcurrentModificationException
list.stream().forEach(item -> list.remove(item));

// CORRECT
list = list.stream().filter(item -> !shouldRemove(item)).collect(Collectors.toList());
```

## How This Connects to Other Topics
Stream programs are the practical application of **Functional Interfaces** and **Lambda expressions**. `Collectors.groupingBy` connects to **HashMap**. `findFirst()` and `max()` return an **Optional**.

## Quick-Reference Cheat Sheet

| Task | Stream Expression |
|---|---|
| Filter | `.filter(n -> n > 5)` |
| Transform | `.map(n -> n * 2)` |
| Collect to List | `.collect(Collectors.toList())` |
| Sum | `.mapToInt(x -> x).sum()` |
| Count | `.count()` |
| Max | `.max(Comparator.comparingInt(...))` |
| Distinct + Sorted | `.distinct().sorted()` |
| Group by field | `.collect(Collectors.groupingBy(Entity::getField))` |
| Join strings | `.collect(Collectors.joining(", "))` |
| Any match | `.anyMatch(n -> n > 10)` |
| Flatten nested | `.flatMap(Collection::stream)` |


═══════════════════════════════════════════════════
TOPIC 48: Java Collections Coding and Getters/Setters
═══════════════════════════════════════════════════

## What Is It?
This topic covers two related practical skills. First: writing code that uses **Java Collections** (List, Set, Map, Queue) to solve common programming problems — adding, removing, iterating, sorting, and searching. Second: **Getters and Setters** — the `getName()`/`setName()` methods that provide controlled public access to private fields. Getters and setters are inseparable from collections work because real programs store objects (not primitives) in collections, and you access those objects' data through getters.

## Why Does It Exist? (The Problem It Solves)
Collections solve the problem of "I have many things to manage." Arrays are fixed-size and lack built-in operations. Collections are dynamic, typed, and come with rich APIs. Getters and setters solve **encapsulation** — a setter lets you add validation: "I will not accept a negative age." The private field + public getter/setter pair is the standard building block of every Java POJO.

## Where Most People Get Confused
- **`List` allows duplicates, `Set` does not.** Beginners store things in a `List` when they actually want uniqueness.
- **`HashMap` has no guaranteed iteration order.** Use `LinkedHashMap` for insertion-order iteration.
- **Getters should never modify state** — a getter named `getName()` should ONLY return the name.
- **`this.fieldName` in a setter** — `this.name = name` is the setter body. `name = name` (without `this`) is a no-op.
- **`Map.getOrDefault(key, defaultValue)`** — avoids `NullPointerException` when a key does not exist.

## Mental Model / Analogy
A **POJO with getters/setters** is like a filing cabinet drawer with a lock. The drawer (private field) holds the document (value). The "get" slot lets you read the document. The "set" slot lets you insert a new document, but a security guard (the setter method) checks it first. The `List`, `Set`, and `Map` collections are different types of trays on top of that cabinet.

## Core Mechanics (How It Actually Works)

**POJO structure:**
```
private field + public getter + public setter = standard Java Bean / POJO
```

JavaBean conventions:
- `getFieldName()` for non-boolean fields
- `isFieldName()` for boolean fields
- `setFieldName(value)` for mutation

| Operation | List | Set | Map |
|---|---|---|---|
| Add | `add(e)` | `add(e)` | `put(k, v)` |
| Remove | `remove(e)` or `remove(index)` | `remove(e)` | `remove(k)` |
| Check contains | `contains(e)` | `contains(e)` | `containsKey(k)` |
| Sort | `Collections.sort(list)` | TreeSet is auto-sorted | Use TreeMap |

## Syntax / API Reference

```java
public class Product {
    private int id;
    private String name;
    private double price;

    public Product(int id, String name, double price) {
        this.id = id;
        this.name = name;
        this.price = price;
    }

    public int    getId()    { return id; }
    public String getName()  { return name; }
    public double getPrice() { return price; }

    public void setPrice(double price) {
        if (price < 0) throw new IllegalArgumentException("Price cannot be negative");
        this.price = price;
    }
    public void setName(String name) {
        if (name == null || name.isBlank()) throw new IllegalArgumentException("Name required");
        this.name = name;
    }
}
```

## Real-World Implementation Examples

**Example 1 — List, Set, and Map operations with a POJO**

```java
import java.util.*;
import java.util.stream.*;

public class CollectionsCodingDemo {

    static class Student {
        private String name;
        private int marks;

        public Student(String name, int marks) { this.name = name; this.marks = marks; }
        public String getName()  { return name; }
        public int    getMarks() { return marks; }
        public void   setMarks(int marks) {
            if (marks < 0 || marks > 100) throw new IllegalArgumentException("Invalid marks");
            this.marks = marks;
        }
        @Override public String toString() { return name + "(" + marks + ")"; }
    }

    public static void main(String[] args) {

        List<Student> students = new ArrayList<>();
        students.add(new Student("Alice", 88));
        students.add(new Student("Bob",   72));
        students.add(new Student("Carol", 95));
        students.add(new Student("Dave",  72));

        // Sort by marks descending
        students.sort(Comparator.comparingInt(Student::getMarks).reversed());
        System.out.println("By marks desc: " + students);

        // Filter students with marks >= 85 using stream + getter
        List<String> highScorers = students.stream()
            .filter(s -> s.getMarks() >= 85)
            .map(Student::getName)
            .collect(Collectors.toList());
        System.out.println("High scorers: " + highScorers);

        // Set — unique subjects
        Set<String> subjects = new LinkedHashSet<>();
        subjects.add("Maths");
        subjects.add("Science");
        subjects.add("Maths"); // silently ignored
        System.out.println("Subjects: " + subjects);

        // Map — student name -> marks
        Map<String, Integer> scoreMap = new LinkedHashMap<>();
        for (Student s : students) {
            scoreMap.put(s.getName(), s.getMarks());
        }
        int aliceScore = scoreMap.getOrDefault("Alice", 0);
        System.out.println("Alice score: " + aliceScore);

        // Find student with maximum marks from map
        String topFromMap = Collections.max(
            scoreMap.entrySet(),
            Map.Entry.comparingByValue()
        ).getKey();
        System.out.println("Top from map: " + topFromMap);
    }
}
```

**Example 2 — Frequency count, grouping, and removing duplicates**

```java
import java.util.*;
import java.util.stream.*;

public class CollectionPatternsDemo {

    public static void main(String[] args) {

        // 1. Count word frequency
        String sentence = "the cat sat on the mat the cat";
        Map<String, Long> wordFreq = Arrays.stream(sentence.split(" "))
            .collect(Collectors.groupingBy(w -> w, Collectors.counting()));
        wordFreq.forEach((word, count) -> System.out.println(word + " -> " + count));

        // 2. Remove duplicates preserving order
        List<Integer> withDups = Arrays.asList(3, 1, 4, 1, 5, 9, 2, 6, 5, 3);
        List<Integer> noDups = new ArrayList<>(new LinkedHashSet<>(withDups));
        System.out.println("No duplicates: " + noDups);

        // 3. Group numbers into even and odd
        List<Integer> nums = Arrays.asList(1, 2, 3, 4, 5, 6, 7, 8, 9, 10);
        Map<Boolean, List<Integer>> partitioned = nums.stream()
            .collect(Collectors.partitioningBy(n -> n % 2 == 0));
        System.out.println("Even: " + partitioned.get(true));
        System.out.println("Odd:  " + partitioned.get(false));

        // 4. Check if two Lists have any common elements
        List<String> list1 = Arrays.asList("apple", "banana", "cherry");
        List<String> list2 = Arrays.asList("banana", "grape", "kiwi");
        Set<String> set1 = new HashSet<>(list1);
        boolean hasCommon = list2.stream().anyMatch(set1::contains);
        System.out.println("Common elements? " + hasCommon);
    }
}
```

## Where Is This Used in Production?
- Spring MVC controllers receive JSON bodies that Jackson deserializes into POJOs — Jackson calls the **setters** to populate the object.
- Spring Data JPA entities use getters to expose fields to Hibernate for persistence.
- Every REST Assured test that deserializes a response into a POJO calls getters to assert values.

## Common Mistakes & How to Avoid Them

**Mistake 1 — `this` missing in setter (silent bug)**
```java
// WRONG — assigns parameter to itself; field unchanged
public void setName(String name) { name = name; }

// CORRECT
public void setName(String name) { this.name = name; }
```

**Mistake 2 — Iterating and modifying a List simultaneously**
```java
// WRONG — ConcurrentModificationException
for (String item : list) {
    if (item.equals("remove_me")) list.remove(item);
}

// CORRECT
list.removeIf(item -> item.equals("remove_me"));
```

**Mistake 3 — Using `==` to compare Strings in a Map lookup**
```java
// WRONG
map.get(inputString == "Alice"); // compares references

// CORRECT
map.get("Alice"); // HashMap uses .equals() internally
```

## How This Connects to Other Topics
Getters and setters are the foundation for **REST Assured POJO serialization/deserialization**. Collections coding applies **Comparable/Comparator** for custom sorting. `groupingBy` and `partitioningBy` bridge **Streams** with **Collections**.

## Quick-Reference Cheat Sheet

| Task | Code Pattern |
|---|---|
| List sorted by field | `list.sort(Comparator.comparingInt(Obj::getField))` |
| Map from object list | `.collect(Collectors.toMap(Obj::getKey, Obj::getVal))` |
| Group objects by field | `.collect(Collectors.groupingBy(Obj::getDept))` |
| Remove duplicates, keep order | `new ArrayList<>(new LinkedHashSet<>(list))` |
| Word frequency | `Arrays.stream(s.split(" ")).collect(groupingBy(w->w, counting()))` |
| Safe getter from map | `map.getOrDefault(key, defaultValue)` |
| Getter naming | `getFieldName()` / `isFieldName()` for boolean |
| Setter with `this` | `this.field = parameterName;` |


═══════════════════════════════════════════════════
TOPIC 49: SonarQube and Clean Code / Naming Conventions
═══════════════════════════════════════════════════

## What Is It?
**SonarQube** is a static code analysis platform. You point it at your source code, and it automatically scans for bugs, security vulnerabilities, code smells, and test coverage gaps — without running the application. **Clean Code** is the discipline of writing code that other developers can read and understand quickly. **Naming conventions** are the agreed-upon rules for how you name classes, methods, variables, and packages in Java — the single most impactful clean-code practice because names are what you read first.

## Why Does It Exist? (The Problem It Solves)
Code is read far more often than it is written. Unclear names, long methods, and duplicated logic turn small codebases into maintenance nightmares. SonarQube automates the detection of these problems consistently and immediately. It acts as a permanent "quality gate" that prevents bad code from being merged.

## Where Most People Get Confused
- **SonarQube does not test your application.** It analyses the text of your source code. Your CI pipeline runs unit tests AND SonarQube as two separate steps.
- **"Code smell" is not a bug.** It is a pattern that indicates a deeper problem — e.g., a 300-line method is not wrong per se, but it signals low maintainability.
- **Quality Gate vs Quality Profile** — The **Quality Profile** defines which rules to check. The **Quality Gate** defines the pass/fail threshold. They are two different settings.
- **Naming conventions are enforced by convention, not by the compiler.** Java compiles `int X = 5;` fine, but convention requires `int x = 5;`.
- **`camelCase` vs `PascalCase`** — Variables and methods use `camelCase`. Class names use `PascalCase`. Constants use `UPPER_SNAKE_CASE`.

## Mental Model / Analogy
SonarQube is like a building inspector. The **Quality Profile** is the building code book — the list of standards the inspector checks. The **Quality Gate** is the inspector's pass/fail decision. Clean code naming is like street signs: good names (`PaymentService`, `calculateTax`) tell you exactly where you are. Bad names (`PS`, `calc`, `data2`) make navigation impossible.

## Core Mechanics (How It Actually Works)

**SonarQube workflow:**
1. Developer pushes code.
2. CI pipeline compiles code and runs unit tests.
3. CI pipeline runs `mvn sonar:sonar`.
4. SonarQube evaluates analysis against Quality Profile and Quality Gate.
5. If Quality Gate fails: CI build fails; PR cannot be merged.

**SonarQube issue types:**

| Type | Meaning |
|---|---|
| Bug | Definite error — code that will behave incorrectly |
| Vulnerability | Security flaw — SQL injection risk, hardcoded password |
| Code Smell | Maintainability issue — long method, dead code |
| Security Hotspot | Potential security risk requiring manual review |

**Java Naming Conventions:**

| Element | Convention | Example |
|---|---|---|
| Package | all lowercase | `com.example.service` |
| Class / Interface | PascalCase | `UserAccountService` |
| Method | camelCase verb | `calculateTax()`, `getUserById()` |
| Variable | camelCase noun | `userName`, `totalPrice` |
| Constant | UPPER_SNAKE_CASE | `MAX_RETRY_COUNT` |
| Boolean | `is`/`has`/`can` prefix | `isActive`, `hasPermission()` |
| Test method | describes what is tested | `shouldReturnUserWhenIdIsValid()` |

## Syntax / API Reference

```xml
<!-- Maven POM SonarQube plugin -->
<plugin>
    <groupId>org.sonarsource.scanner.maven</groupId>
    <artifactId>sonar-maven-plugin</artifactId>
    <version>3.10.0.2594</version>
</plugin>
```

```bash
mvn clean verify sonar:sonar \
  -Dsonar.projectKey=my-project \
  -Dsonar.host.url=http://localhost:9000 \
  -Dsonar.login=myAuthToken
```

## Real-World Implementation Examples

**Example 1 — SonarQube catches real issues: before and after**

```java
// BEFORE — multiple SonarQube issues

public class u {                               // Code Smell: not PascalCase
    static String s = "jdbc:mysql://localhost"; // Vulnerability: hardcoded connection string

    public int calc(int a, int b, int c,       // Code Smell: unclear name, too many params
                    int d, int e, int f) {
        if (a > 0) {
            if (b > 0) {
                if (c > 0) {                   // Code Smell: deeply nested conditions
                    return a + b + c + d + e + f;
                }
            }
        }
        return 0;
    }

    public void doStuff(Object obj) {
        String result = (String) obj;          // Bug: ClassCastException risk
        System.out.println(result.length());   // Bug: NullPointerException risk
    }
}

// AFTER — clean version

public class OrderCalculator {
    private static final String DB_URL = System.getenv("DB_URL");

    public int calculateOrderTotal(int basePrice, int taxAmount, int discount) {
        if (basePrice <= 0 || taxAmount < 0 || discount < 0) {
            return 0;
        }
        return basePrice + taxAmount - discount;
    }

    public void printObjectLength(Object obj) {
        if (obj instanceof String str) {
            System.out.println(str.length());
        }
    }
}
```

**Example 2 — Naming conventions in a real service class**

```java
package com.example.service;

public class UserAccountService {

    private static final int MAX_LOGIN_ATTEMPTS = 3;  // UPPER_SNAKE_CASE constant
    private final UserRepository userRepository;       // camelCase field

    public UserAccountService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    // camelCase method: verb + noun
    public Optional<User> findUserById(long userId) {
        return userRepository.findById(userId);
    }

    // boolean method: "is" prefix
    public boolean isAccountLocked(String email) {
        User user = userRepository.findByEmail(email)
            .orElseThrow(() -> new UserNotFoundException(email));
        return user.getFailedLoginCount() >= MAX_LOGIN_ATTEMPTS;
    }

    // void method: imperative verb phrase
    public void resetFailedLoginCount(String email) {
        userRepository.findByEmail(email)
            .ifPresent(user -> {
                user.setFailedLoginCount(0);
                userRepository.save(user);
            });
    }

    // returns collection: plural noun
    public List<User> findActiveUsers() {
        return userRepository.findAllByActiveTrue();
    }
}
```

## Where Is This Used in Production?
- Almost every enterprise Java team integrates SonarQube into their CI/CD pipeline. PRs cannot be merged unless the Quality Gate passes.
- SonarCloud (SaaS version) is used by open-source projects on GitHub.
- Lombok's `@Getter` and `@Setter` auto-generate getter/setter methods following the exact naming convention — which is why Jackson can deserialize Lombok-annotated classes.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Abbreviating names**
```java
// WRONG
double prc = calcTx(amt, rt);

// CORRECT
double finalPrice = calculateTaxInclusivePrice(baseAmount, taxRate);
```

**Mistake 2 — Boolean variables without `is`/`has`/`can`**
```java
// WRONG
boolean active = checkStatus();
if (active) { ... }

// CORRECT
boolean isActive = checkStatus();
if (isActive) { ... }
```

**Mistake 3 — One-letter variable names outside of short loops**
```java
// WRONG
employees.forEach(e -> sendEmail(e));

// CORRECT
employees.forEach(employee -> sendEmail(employee));
// OR
employees.forEach(this::sendEmail);
```

## How This Connects to Other Topics
SonarQube enforces many **SOLID Principles** programmatically — Single Responsibility violations show up as "method too complex" or "class too large." Clean naming supports the **Builder Design Pattern** where method names like `withName(...)` and `build()` create a self-documenting API.

## Quick-Reference Cheat Sheet

| Element | Rule | Example |
|---|---|---|
| Package | lowercase | `com.example.api` |
| Class | PascalCase | `PaymentService` |
| Method | camelCase verb | `processPayment()` |
| Variable | camelCase noun | `orderTotal` |
| Constant | UPPER_SNAKE_CASE | `MAX_RETRIES` |
| Boolean | `is`/`has`/`can` prefix | `isValid`, `hasRole()` |
| SonarQube Bug | Definite code error | Fix immediately |
| SonarQube Vulnerability | Security risk | Fix before release |
| SonarQube Code Smell | Maintainability issue | Refactor in next sprint |
| Quality Gate | Pass/fail threshold | Blocks merge if failed |


═══════════════════════════════════════════════════
TOPIC 50: Test Plan and Test Strategy
═══════════════════════════════════════════════════

## What Is It?
A **Test Strategy** is a high-level document that describes the organisation's overall approach to software testing. It is written once and applies to the entire organisation or product line. It answers: "What is our philosophy on testing? What types of testing do we do? What tools do we use?" A **Test Plan** is a project-specific document written for a particular release or sprint. It answers: "For THIS feature/release, what are we testing? Who is testing it? When? What are the entry and exit criteria? What are the risks?"

Think of the Test Strategy as the company's constitution and the Test Plan as the legislation passed for a specific bill.

## Why Does It Exist? (The Problem It Solves)
Without a Test Strategy, every team tests differently — inconsistent quality across the product. Without a Test Plan, a testing phase lacks direction: testers do not know what is in scope, what is out of scope, what "done" looks like, or what happens if a dependency is unavailable. Both documents are communication tools that align developers, testers, managers, and stakeholders on quality expectations before testing begins.

## Where Most People Get Confused
- **Test Strategy is NOT a Test Plan.** The Strategy is broad and long-lived. The Plan is narrow and short-lived. Junior testers commonly conflate them in interviews.
- **Test Plan is NOT a test case document.** It describes WHAT will be tested and how, not the step-by-step test cases themselves.
- **Entry criteria vs Exit criteria** — Entry criteria are the conditions required BEFORE testing starts. Exit criteria are the conditions that signal testing is DONE. Without these, testing phases start too early and end arbitrarily.
- **Risk-based testing is part of both documents.** Not every feature gets equal testing. High-risk areas receive deeper coverage.
- **A Test Plan can exist at multiple levels** — Master Test Plan (entire project), Level Test Plans (unit, integration, system, UAT).

## Mental Model / Analogy
If software delivery is a military operation, the **Test Strategy** is the military doctrine — the handbook that says "we believe in defence-in-depth, we use these weapons." The **Test Plan** is the mission briefing for a specific operation — "on Thursday at 0600, Team A tests the northern flank (checkout flow), the mission succeeds when all objectives are secured (exit criteria met), and we abort if resupply fails (risk and contingency)."

## Core Mechanics (How It Actually Works)

**Standard Test Strategy contents:**

| Section | Content |
|---|---|
| Purpose and Scope | What the strategy covers |
| Testing Approach | Types of testing (unit, integration, system, UAT, performance) |
| Testing Levels | Who is responsible for what level |
| Testing Tools | Selenium, TestNG, REST Assured, JMeter, etc. |
| Defect Management | Bug tracking tool, severity definitions, SLA |
| Metrics | Test coverage %, defect density, pass rate |
| Entry/Exit Criteria | Standard thresholds applied to all projects |

**Standard Test Plan contents (IEEE 829 structure):**

| Section | Content |
|---|---|
| Test Items | What is being tested (features, builds, versions) |
| Features to Be Tested | In-scope functionality |
| Features NOT to Be Tested | Explicitly out-of-scope |
| Testing Approach | Manual, automated, exploratory |
| Entry Criteria | Conditions required to START testing |
| Exit Criteria | Conditions required to STOP testing |
| Test Deliverables | Test cases, scripts, reports, logs |
| Testing Tasks | Schedule with owner assignments |
| Environmental Needs | Test environments, data, tools, access |
| Risks and Contingencies | Known risks and mitigation plans |

## Syntax / API Reference

```
TEST PLAN — Version 1.0
Project:  E-Commerce Checkout Flow (Sprint 14)
Author:   QA Lead
Date:     2026-05-19

1. TEST ITEMS
   - Feature: Guest Checkout (US-1042)
   - Build: v2.14.0-RC1

2. FEATURES TO BE TESTED
   - Guest checkout full flow (cart -> payment -> confirmation)
   - Promo code: valid, expired, maximum usage reached

3. FEATURES NOT TO BE TESTED
   - Existing logged-in user checkout (covered in regression suite)

4. ENTRY CRITERIA
   - v2.14.0-RC1 deployed to staging environment
   - Smoke test suite passes with 100%

5. EXIT CRITERIA
   - 95% or more of test cases passed
   - 0 open Blocker/Critical bugs

6. RISKS AND CONTINGENCIES
   - Risk: Payment gateway sandbox unavailable
     Mitigation: Use mock service

7. TESTING APPROACH
   - Automated regression: Selenium + TestNG (200 tests, nightly)
   - Manual exploratory: 2 sessions for new features
   - API testing: REST Assured for payment service contracts
```

## Real-World Implementation Examples

**Example 1 — Entry and Exit Criteria applied in a CI pipeline**

```yaml
# Jenkins pipeline applying entry/exit criteria automatically
stages:
  - name: Deploy to Staging

  - name: Entry Gate — Smoke Tests
    steps:
      - run: mvn test -Dtest=SmokeRunner
      - failIf: smokePassRate < 100%

  - name: Regression Testing
    steps:
      - run: mvn test -Dtest=RegressionRunner

  - name: Exit Gate — Quality Check
    steps:
      - checkSonarQube: qualityGate == PASSED
      - checkResults: passRate >= 95%
      - checkDefects: openBlockerCount == 0
      - approveRelease: if all gates pass
```

**Example 2 — Risk-based test prioritisation**

```
RISK REGISTER — Payment Gateway (US-1042)

Risk Level: HIGH
Reason: New vendor, PCI-DSS compliance required, handles real transactions

Test coverage decision:
  - Positive flows:  3 test cases
  - Negative flows: 12 test cases (declined cards, expired cards, network timeout)
  - Edge cases:      8 test cases (currency mismatch, max transaction limit)
  - Security tests:  5 test cases (SQL injection, XSS, token replay)
  Total:            28 test cases — HIGH coverage

Compare with: Promo Code Banner text (LOW RISK)
  - Visual verification only: 2 test cases

Risk-based allocation ensures the team's limited time is spent on what matters most.
```

## Where Is This Used in Production?
- Every formal SDLC (Waterfall, V-Model) and scaled agile framework (SAFe) requires a Test Plan as a release gate artefact.
- ISTQB certification examinations test candidates on the contents and differences between these two documents.
- Enterprise companies (banking, insurance, healthcare) require sign-off on Test Plans from both QA and business stakeholders.
- Modern agile teams use lightweight Test Plans — a single Confluence page with entry/exit criteria and risks — but the same sections apply.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Writing exit criteria as "all tests pass"**
```
WRONG: "Testing is complete when all tests pass."
Why wrong: 5 weak tests passing declares "done" with no real quality bar.

CORRECT: "Testing complete when:
 - At least 200 test cases executed
 - Pass rate >= 95%
 - 0 open Blocker or Critical defects
 - Test coverage >= 80% on changed code (SonarQube)"
```

**Mistake 2 — Confusing Test Strategy with Test Plan in an interview**

Strategy = company/product-wide, long-lived. Plan = project/release-specific, short-lived. Use the analogy: strategy = constitution, plan = legislation for a specific law.

**Mistake 3 — Not listing features NOT to be tested**

Omitting the "out of scope" section leads to scope creep — stakeholders assume everything is being tested, and the project delays.

**Mistake 4 — Ignoring risk in test prioritisation**

Testing every feature equally (10 test cases each) regardless of criticality means a payment bug gets the same coverage as a colour theme change.

## How This Connects to Other Topics
The Test Plan references **STLC Phases** because each STLC phase has its own entry/exit criteria defined in the plan. The **Bug Life Cycle** is triggered by defects found during the test execution phase described in the Test Plan. Selenium, TestNG, Cucumber, and REST Assured are all listed in the Test Strategy under "Testing Tools."

## Quick-Reference Cheat Sheet

| Dimension | Test Strategy | Test Plan |
|---|---|---|
| Scope | Organisation/product-wide | Single project/release/sprint |
| Lifespan | Long-lived (months/years) | Short-lived (sprint/release) |
| Author | QA Manager / Architect | QA Lead / Senior QA |
| Updated when | Testing philosophy changes | Every major release/sprint |
| Contains | Testing types, tools, standards | Scope, schedule, criteria, risks |
| Entry Criteria | Standard thresholds | Release-specific conditions |
| Exit Criteria | Standard quality bars | Release-specific pass/fail conditions |
