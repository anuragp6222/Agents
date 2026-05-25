
═══════════════════════════════════════════════════
TOPIC 18: Java 8 — Functional Interfaces and Lambda Expressions
═══════════════════════════════════════════════════

## What Is It?
A functional interface is an interface with exactly ONE abstract method. This single-method contract allows it to be implemented using a lambda expression — a short, anonymous function written inline without creating a named class. Java 8 ships with built-in functional interfaces in the java.util.function package: Predicate (test a condition), Function (transform a value), Consumer (perform an action), Supplier (produce a value), and BiFunction (two inputs, one output).

## Why Does It Exist? (The Problem It Solves)
Before Java 8, passing behavior (a function) to a method required creating an entire anonymous class — 5–8 lines of boilerplate for what is conceptually one line of logic. Functional interfaces + lambdas collapse this to a single readable expression. They enable functional programming style: treating functions as data that can be passed, stored, and composed.

## Where Most People Get Confused
- A functional interface can ONLY have one abstract method but CAN have multiple default/static methods — those do not count.
- @FunctionalInterface annotation is optional but strongly recommended — the compiler will then verify the one-abstract-method rule and catch mistakes.
- Lambda vs anonymous class: a lambda is not just syntactic sugar — it is a more efficient mechanism (no separate class file created at compile time).
- Predicate returns BOOLEAN. Function<T,R> transforms T to R. Consumer<T> takes T and returns NOTHING (void). Supplier<T> takes NOTHING and returns T.
- BiFunction<T, U, R>: takes TWO inputs of types T and U, returns type R. Used when a transformation needs two inputs.

## Mental Model / Analogy
A functional interface is a one-button remote control. The button does ONE thing. You can swap out what that one button does by handing someone a different instruction card (lambda). A Predicate's button answers YES or NO. A Function's button transforms input into output. A Consumer's button DOES something (side effect, no result). A Supplier's button PRODUCES something (no input needed).

## Core Mechanics (How It Actually Works)

Lambda syntax evolution:
// Before Java 8 — anonymous class
Runnable r = new Runnable() {
    @Override
    public void run() {
        System.out.println("Running");
    }
};

// Java 8 lambda — same thing, 1 line
Runnable r = () -> System.out.println("Running");

Lambda syntax rules:
// No parameters:
() -> expression

// One parameter (parentheses optional):
x -> x * 2
(x) -> x * 2  // same thing

// Multiple parameters:
(x, y) -> x + y

// Multi-line body — use curly braces and explicit return:
(x, y) -> {
    int sum = x + y;
    return sum;
}

Built-in Functional Interfaces:

// PREDICATE<T> — takes T, returns boolean
// Use when: filtering, testing a condition
Predicate<String> isLong = s -> s.length() > 5;
System.out.println(isLong.test("Hello"));   // false (length 5)
System.out.println(isLong.test("Testing")); // true (length 7)

// Predicate.and(), or(), negate() — compose predicates
Predicate<String> startsWithA = s -> s.startsWith("A");
Predicate<String> longAndStartsA = isLong.and(startsWithA);
System.out.println(longAndStartsA.test("Anurag")); // true (length 6, starts with A)

// FUNCTION<T, R> — takes T, returns R
// Use when: transforming/mapping one type to another
Function<String, Integer> strLength = s -> s.length();
System.out.println(strLength.apply("Hello")); // 5

// CONSUMER<T> — takes T, returns nothing (void)
// Use when: printing, saving, sending — side effects
Consumer<String> printer = s -> System.out.println("LOG: " + s);
printer.accept("Test started"); // LOG: Test started

// SUPPLIER<T> — takes nothing, returns T
// Use when: lazy initialization, generating test data, default values
Supplier<String> randomId = () -> "ID_" + System.currentTimeMillis();
System.out.println(randomId.get()); // ID_1716040123456

// BIFUNCTION<T, U, R> — takes T and U, returns R
BiFunction<String, Integer, String> repeat = (s, n) -> s.repeat(n);
System.out.println(repeat.apply("QA", 3)); // QAQAQA

// Custom functional interface with @FunctionalInterface
@FunctionalInterface
public interface Validator<T> {
    boolean validate(T value);
    // Can have default methods — they do not count toward the "one abstract method" rule
    default boolean validateAndLog(T value) {
        boolean result = validate(value);
        System.out.println("Validation of " + value + ": " + result);
        return result;
    }
}

Validator<String> emailValidator = email -> email.contains("@") && email.contains(".");
System.out.println(emailValidator.validate("test@example.com")); // true
emailValidator.validateAndLog("notanemail");                      // Validation of notanemail: false

## Real-World Implementation Example
Scenario: A test data utility uses functional interfaces to build flexible, composable validation and transformation logic for API test payloads.

import java.util.function.*;
import java.util.*;

public class TestDataUtils {

    // Predicate — reusable validation conditions
    public static Predicate<String> notEmpty = s -> s != null && !s.isEmpty();
    public static Predicate<String> validEmail = s -> s != null && s.matches(".*@.*\\..*");

    // Function — transformation
    public static Function<String, String> toLowerTrimmed = s -> s.trim().toLowerCase();

    // Supplier — test data generation (lazy — only runs when .get() is called)
    public static Supplier<String> generateTestEmail =
        () -> "testuser_" + System.currentTimeMillis() + "@test.com";

    // Consumer — logging side effect
    public static Consumer<String> logRequest = payload ->
        System.out.println("[REQUEST] " + payload);

    public static void main(String[] args) {
        // Compose predicates: email must be non-empty AND valid format
        Predicate<String> validUserEmail = notEmpty.and(validEmail);

        String email1 = "anurag@test.com";
        String email2 = "invalid-email";

        System.out.println(validUserEmail.test(email1)); // true
        System.out.println(validUserEmail.test(email2)); // false

        // Transform user input before sending to API
        String rawInput = "  ANURAG@TEST.COM  ";
        String cleaned = toLowerTrimmed.apply(rawInput); // "anurag@test.com"

        // Generate unique test email for each test run
        String testEmail = generateTestEmail.get(); // "testuser_1716040123@test.com"

        // Log the request payload before sending
        String requestBody = "{\"email\": \"" + testEmail + "\"}";
        logRequest.accept(requestBody); // [REQUEST] {"email": "testuser_..."}

        // BiFunction — build a personalized greeting for test assertions
        BiFunction<String, String, String> buildGreeting =
            (name, role) -> "Welcome, " + name + " (" + role + ")";
        System.out.println(buildGreeting.apply("Anurag", "QA Lead")); // Welcome, Anurag (QA Lead)
    }
}

## Where Is This Used in Production?
Predicates are used in Stream's filter() — every .filter(x -> x.getAge() > 18) is a Predicate. Functions are used in Stream's map(). Consumers are used in Stream's forEach() and Collection's forEach(). Suppliers are used for lazy initialization in Optional.orElseGet(), log4j's lazy message evaluation, and Spring's bean factories. BiFunction appears in Map.merge() and Stream collectors.

## Common Mistakes & How to Avoid Them

Mistake 1 — Adding two abstract methods to a @FunctionalInterface:
@FunctionalInterface
public interface MyFunc {
    void doThis();
    void doThat(); // COMPILE ERROR — functional interface can only have one abstract method
}

Mistake 2 — Forgetting which functional interface returns void vs boolean:
// Consumer takes input, returns void (void, not boolean)
Consumer<String> c = s -> s.length(); // COMPILE ERROR — Consumer expects void, not int

// Predicate takes input, returns boolean
Predicate<String> p = s -> s.length(); // COMPILE ERROR — must return boolean

// RIGHT:
Consumer<String> c = s -> System.out.println(s.length()); // void — prints, returns nothing
Predicate<String> p = s -> s.length() > 5;               // returns boolean

Mistake 3 — Using Supplier when Consumer was intended (or vice versa):
// Supplier = produces value, takes nothing
Supplier<String> name = () -> "Anurag"; // () → output

// Consumer = consumes value, produces nothing
Consumer<String> print = s -> System.out.println(s); // input → void

// Do not mix them up when passing to Stream methods

## How This Connects to Other Topics
Functional interfaces are the direct prerequisite for the Stream API — every Stream operation (filter, map, forEach, collect) takes a functional interface as its parameter. Method references are a shorthand for lambdas pointing to existing methods. Optional's orElseGet() takes a Supplier. The entire lambda-based approach also powers TestNG's DataProvider when combined with streams.

## Quick-Reference Cheat Sheet
| Interface        | Input(s)  | Returns | Abstract Method | Common Use              |
|------------------|-----------|---------|-----------------|-------------------------|
| Predicate<T>     | T         | boolean | test(T t)       | filter(), validation    |
| Function<T,R>    | T         | R       | apply(T t)      | map(), transformation   |
| Consumer<T>      | T         | void    | accept(T t)     | forEach(), logging      |
| Supplier<T>      | none      | T       | get()           | lazy init, test data    |
| BiFunction<T,U,R>| T, U      | R       | apply(T t, U u) | two-input transforms    |
| Runnable         | none      | void    | run()           | thread tasks            |
| Callable<V>      | none      | V       | call()          | thread tasks with return|


═══════════════════════════════════════════════════
TOPIC 19: Java 8 — Method References, Constructor References and Optional
═══════════════════════════════════════════════════

## What Is It?
A method reference is a compact way to write a lambda when the lambda does nothing other than call an existing method. Instead of x -> System.out.println(x), you write System.out::println. A constructor reference is the same idea but calls a constructor: () -> new User() becomes User::new. Optional<T> is a container object that may or may not hold a non-null value — it forces you to handle the "value might be absent" case explicitly, preventing NullPointerExceptions.

## Why Does It Exist? (The Problem It Solves)
Method references reduce boilerplate: a lambda that just delegates to an existing method is pure noise. The method reference removes that noise and keeps the code readable. Optional was introduced because null is ambiguous — a method returning null could mean "not found", "error occurred", or "intentionally empty." Optional makes the absence of a value a first-class concept with a clear API for handling it.

## Where Most People Get Confused
- Four types of method references exist and they look similar but have different semantics (static, instance on specific object, instance on parameter, constructor).
- Optional.get() is dangerous — if the value is absent, it throws NoSuchElementException. Always use isPresent() first OR use the safer orElse()/orElseGet()/orElseThrow().
- orElse(value) evaluates the default expression EAGERLY (the expression runs even if the value IS present). orElseGet(supplier) evaluates LAZILY (supplier runs only when value is absent). This matters when the default computation is expensive.
- Optional should only be used as a RETURN TYPE. Do not use it as a method parameter type or a field type — that is considered an anti-pattern.

## Mental Model / Analogy
Method reference = a shortcut on your phone. Instead of writing out the full instruction "open the phone, find contacts, find Mum, press call," you just tap the heart icon that already knows to call Mum. The action exists; you are just pointing to it.
Optional = a gift box that MIGHT contain a gift. Before you reach in, you check if there is something inside (isPresent()). If there is nothing, you use a fallback (orElse). You never reach in blindly — that risks a hand injury (NullPointerException).

## Core Mechanics (How It Actually Works)

Four types of method references:

// Type 1: Static method reference  — ClassName::staticMethod
// Lambda: x -> Integer.parseInt(x)
Function<String, Integer> parser = Integer::parseInt;
System.out.println(parser.apply("42")); // 42

// Type 2: Instance method on a specific object — instance::method
// Lambda: s -> s.toUpperCase() where s is a specific variable
String prefix = "TEST";
Supplier<String> upper = prefix::toUpperCase;
System.out.println(upper.get()); // "TEST"

// Type 3: Instance method on an arbitrary parameter — ClassName::instanceMethod
// Lambda: s -> s.toUpperCase() where s is the lambda parameter
Function<String, String> toUpper = String::toUpperCase;
System.out.println(toUpper.apply("hello")); // "HELLO"

// Lambda: (s1, s2) -> s1.compareTo(s2)
java.util.Comparator<String> comp = String::compareTo; // BiFunction-style

// Type 4: Constructor reference — ClassName::new
// Lambda: () -> new ArrayList<>()
Supplier<java.util.ArrayList<String>> listFactory = java.util.ArrayList::new;
java.util.ArrayList<String> newList = listFactory.get();

// Lambda: name -> new User(name)
Function<String, User> userFactory = User::new; // calls User(String) constructor

// In practice — method references in Streams:
List<String> names = java.util.Arrays.asList("Alice", "Bob", "Charlie");
names.stream()
    .map(String::toUpperCase)        // type 3: instance method on parameter
    .forEach(System.out::println);   // type 1: static-equivalent — PrintStream.println

Optional<T>:

// Creating Optional
Optional<String> present = Optional.of("Anurag");   // must be non-null
Optional<String> maybe = Optional.ofNullable(null); // null-safe
Optional<String> empty = Optional.empty();           // explicitly empty

// Checking and getting
System.out.println(present.isPresent()); // true
System.out.println(empty.isPresent());   // false
System.out.println(present.get());       // "Anurag" — safe because we checked isPresent()

// Safe access patterns:
String name = maybe.orElse("default");              // "default" (evaluated eagerly)
String name2 = maybe.orElseGet(() -> "generated");  // "generated" (evaluated lazily)
String name3 = maybe.orElseThrow(() ->
    new IllegalStateException("Name required"));     // throws if empty

// Transform with Optional (stays inside Optional if present):
Optional<Integer> length = present.map(String::length); // Optional.of(6)
System.out.println(length.orElse(0)); // 6

// ifPresent — Consumer-style action, does nothing if empty:
present.ifPresent(System.out::println); // prints "Anurag"
empty.ifPresent(System.out::println);   // prints nothing

## Real-World Implementation Example
Scenario: An API utility method returns an Optional for a user's email address, and a stream pipeline uses method references for concise transformation.

import java.util.*;
import java.util.function.*;
import java.util.stream.*;

public class UserApiUtils {

    static class User {
        private String name;
        private String email; // might be null for legacy users

        public User(String name, String email) {
            this.name = name;
            this.email = email;
        }
        public String getName() { return name; }
        public String getEmail() { return email; }
    }

    // Returns Optional — caller must handle "not found" case explicitly
    public static Optional<String> getUserEmail(List<User> users, String name) {
        return users.stream()
            .filter(u -> u.getName().equals(name))
            .map(User::getEmail)                   // method reference — User.getEmail()
            .filter(Objects::nonNull)              // method reference — Objects.nonNull()
            .findFirst();                          // returns Optional<String>
    }

    public static void main(String[] args) {
        List<User> users = Arrays.asList(
            new User("Alice", "alice@test.com"),
            new User("Bob", null),                 // no email
            new User("Charlie", "charlie@test.com")
        );

        // Get email for "Alice" — present
        String aliceEmail = getUserEmail(users, "Alice")
            .orElse("no-email@default.com");
        System.out.println("Alice: " + aliceEmail); // alice@test.com

        // Get email for "Bob" — null email, Optional is empty after filter
        String bobEmail = getUserEmail(users, "Bob")
            .orElseGet(() -> "generated_" + System.currentTimeMillis() + "@test.com");
        System.out.println("Bob: " + bobEmail); // generated_...@test.com

        // Get email for "Dave" — not in list, findFirst returns empty Optional
        getUserEmail(users, "Dave")
            .ifPresent(email -> System.out.println("Dave: " + email)); // prints nothing

        // Method references in a stream — extract and display all names
        users.stream()
            .map(User::getName)               // type 3 method reference
            .forEach(System.out::println);    // type 2 method reference (System.out is specific instance)
    }
}

## Where Is This Used in Production?
Optional.ofNullable() is the standard pattern in Spring Data repository methods (findById() returns Optional<T>). Method references (String::valueOf, Objects::nonNull) appear throughout Java standard library stream operations. Constructor references (ArrayList::new) are used in Collectors.toCollection().

## Common Mistakes & How to Avoid Them

Mistake 1 — Calling Optional.get() without checking isPresent():
Optional<String> opt = Optional.ofNullable(null);
String s = opt.get(); // NoSuchElementException — the Optional was empty!

// RIGHT:
String s = opt.orElse("default");
// OR:
if (opt.isPresent()) { String s2 = opt.get(); }

Mistake 2 — Using orElse() with an expensive computation:
// WRONG: This DB call runs EVEN IF the Optional is present (eager evaluation)
String name = optional.orElse(expensiveDatabaseCall());

// RIGHT: Use orElseGet() — the lambda runs ONLY if the Optional is empty
String name = optional.orElseGet(() -> expensiveDatabaseCall());

Mistake 3 — Using Optional as a method parameter:
// WRONG: Anti-pattern — do not use Optional as parameter type
public void processUser(Optional<User> user) { ... }

// RIGHT: Use Optional only as return type; pass null or use overloading for parameters
public Optional<User> findUserById(int id) { ... }

## How This Connects to Other Topics
Optional.map() uses a Function (functional interface). Optional.filter() uses a Predicate. Optional.orElseGet() uses a Supplier. This shows how functional interfaces compose across the Java 8 API. Method references in stream pipelines connect directly to the Stream API topic. Constructor references (ClassName::new) connect to the Factory pattern concept.

## Quick-Reference Cheat Sheet
| Method Reference Type      | Syntax                  | Lambda Equivalent             |
|----------------------------|-------------------------|-------------------------------|
| Static method              | ClassName::staticMethod | x -> ClassName.staticMethod(x)|
| Instance on specific object| obj::instanceMethod     | () -> obj.instanceMethod()    |
| Instance on parameter      | ClassName::instanceMethod| x -> x.instanceMethod()      |
| Constructor                | ClassName::new          | () -> new ClassName()         |

| Optional Method        | Behavior                                              |
|------------------------|-------------------------------------------------------|
| Optional.of(value)     | Creates Optional; throws NPE if value is null         |
| Optional.ofNullable(v) | Creates Optional; empty if value is null              |
| Optional.empty()       | Creates empty Optional                                |
| .isPresent()           | True if value present                                 |
| .get()                 | Returns value; throws if empty (use carefully)        |
| .orElse(default)       | Returns value or default (eager evaluation)           |
| .orElseGet(supplier)   | Returns value or supplier result (lazy evaluation)    |
| .orElseThrow(supplier) | Returns value or throws supplied exception            |
| .map(function)         | Transforms value if present; returns new Optional     |
| .filter(predicate)     | Returns empty Optional if predicate fails             |
| .ifPresent(consumer)   | Executes consumer if value present; otherwise nothing |


═══════════════════════════════════════════════════
TOPIC 20: Java 8 — Stream API
═══════════════════════════════════════════════════

## What Is It?
The Stream API provides a way to process collections of data declaratively — describing WHAT you want to happen (filter this, transform that, collect the results) rather than HOW to do it with loops and temporary variables. A Stream is NOT a data structure; it is a pipeline of operations applied to a data source (Collection, array, or generator).

## Why Does It Exist? (The Problem It Solves)
Without Streams, processing a list — filtering, transforming, collecting — requires 10–20 lines of imperative code with temporary variables, loop counters, and conditional logic. Stream pipelines express the same logic in 3–5 lines that read like a sentence. They also support parallel processing with a single method call.

## Where Most People Get Confused
- Streams are LAZY. Intermediate operations (filter, map, flatMap) do NOT execute until a terminal operation (collect, forEach, findFirst, count) is called. Without a terminal operation, nothing happens at all.
- A Stream can only be consumed ONCE. After a terminal operation runs, the stream is exhausted. Calling a second terminal operation throws IllegalStateException.
- map() vs flatMap(): map() transforms each element into one element (1-to-1). flatMap() transforms each element into zero or more elements and FLATTENS the results into one stream (1-to-many, then flatten).
- filter() takes a Predicate, map() takes a Function, forEach() takes a Consumer — connecting Streams directly to the functional interfaces topic.
- Collectors.toList() returns a mutable list. Collectors.toUnmodifiableList() returns an immutable list (Java 10+).
- distinct(), sorted(), and limit() are intermediate operations that alter the content or order.

## Mental Model / Analogy
A Stream pipeline is a factory assembly line. The conveyor belt (stream source) brings in raw materials (data). Each station on the line (intermediate operations: filter, map) does one transformation. At the end of the line, the finished product is boxed up (terminal operation: collect). The belt does not move until the boxing station is turned on (lazy evaluation).

## Core Mechanics (How It Actually Works)

Stream creation:
import java.util.*;
import java.util.stream.*;

List<String> names = Arrays.asList("Alice", "Bob", "Charlie", "Anna", "Brian");

// From a Collection
Stream<String> stream = names.stream();

// From an array
Stream<String> arrStream = Arrays.stream(new String[]{"a", "b"});

// From values
Stream<Integer> nums = Stream.of(1, 2, 3, 4, 5);

Intermediate operations (lazy — no data moves until terminal runs):
names.stream()
    .filter(n -> n.startsWith("A"))     // Predicate: keep only names starting with A
    .map(String::toUpperCase)           // Function: transform each to uppercase
    .sorted()                           // sort alphabetically
    .distinct()                         // remove duplicates
    .limit(5)                           // take only first 5
    .skip(1);                           // skip the first 1 result

Terminal operations (trigger execution):
// Collect to a List
List<String> result = names.stream()
    .filter(n -> n.startsWith("A"))
    .collect(Collectors.toList());

// Count
long count = names.stream().filter(n -> n.length() > 3).count(); // 3

// forEach — action for each element
names.stream().forEach(System.out::println);

// findFirst — returns Optional<T>
Optional<String> first = names.stream().filter(n -> n.startsWith("B")).findFirst();

// anyMatch / allMatch / noneMatch — return boolean
boolean any = names.stream().anyMatch(n -> n.startsWith("C")); // true
boolean all = names.stream().allMatch(n -> n.length() > 2);    // true
boolean none = names.stream().noneMatch(n -> n.isEmpty());     // true

// reduce — aggregate to one value
int sum = Stream.of(1, 2, 3, 4, 5).reduce(0, Integer::sum); // 15

map() vs flatMap():
List<List<String>> nested = Arrays.asList(
    Arrays.asList("Alice", "Bob"),
    Arrays.asList("Charlie", "Dave")
);

// map() — each element stays as a List (produces Stream<List<String>>)
nested.stream()
    .map(List::size)                 // [2, 2] — size of each inner list
    .forEach(System.out::println);

// flatMap() — flattens the inner lists into one flat Stream<String>
nested.stream()
    .flatMap(List::stream)           // Alice, Bob, Charlie, Dave — all in one stream
    .forEach(System.out::println);

Complex pipeline (frequently asked in interviews):
import java.util.*;
import java.util.stream.*;

class Employee {
    String name; String email; int age;
    public Employee(String n, String e, int a) { name=n; email=e; age=a; }
    public String getName() { return name; }
    public String getEmail() { return email; }
    public int getAge() { return age; }
}

List<Employee> employees = Arrays.asList(
    new Employee("Alice", "alice@test.com", 28),
    new Employee("Anna", "ANNA@TEST.COM", 32),
    new Employee("Bob", null, 25),
    new Employee("Anna", "anna@test.com", 32)  // duplicate email (different case)
);

List<String> result = employees.stream()
    .filter(e -> e.getName().startsWith("A"))         // only names starting with A
    .map(Employee::getEmail)                           // extract email
    .filter(Objects::nonNull)                          // skip null emails
    .map(String::toLowerCase)                          // normalize to lowercase
    .distinct()                                        // remove duplicates
    .collect(Collectors.toUnmodifiableList());          // immutable list

System.out.println(result); // [alice@test.com, anna@test.com]

## Syntax / API Reference

// Collectors
Collectors.toList()                    // mutable List
Collectors.toUnmodifiableList()        // immutable List (Java 10+)
Collectors.toSet()                     // Set (no duplicates)
Collectors.toMap(keyFn, valueFn)       // Map<K, V>
Collectors.joining(", ")              // join Strings with delimiter
Collectors.groupingBy(classifier)      // Map<K, List<T>>
Collectors.counting()                  // count elements in each group

// Grouping example
Map<Boolean, List<Employee>> grouped = employees.stream()
    .collect(Collectors.partitioningBy(e -> e.getAge() > 30));
// {true=[Anna], false=[Alice, Bob]}

## Real-World Implementation Example
Scenario: A QA engineer processes an API response — a list of employees — to produce a sorted report of email addresses for employees aged over 25, removing duplicates and null values.

import java.util.*;
import java.util.stream.*;

public class ApiResponseProcessor {

    public static void main(String[] args) {
        List<Employee> employeesFromApi = Arrays.asList(
            new Employee("Alice", "alice@test.com", 28),
            new Employee("Bob", null, 22),
            new Employee("Charlie", "CHARLIE@TEST.COM", 35),
            new Employee("Dave", "dave@test.com", 29),
            new Employee("Eve", "alice@test.com", 31)  // duplicate email
        );

        // Build a sorted, deduplicated list of emails for employees aged 25+
        List<String> emails = employeesFromApi.stream()
            .filter(e -> e.getAge() >= 25)             // age filter
            .map(Employee::getEmail)                   // extract email
            .filter(Objects::nonNull)                  // remove nulls
            .map(String::toLowerCase)                  // normalize case
            .distinct()                                // remove duplicates
            .sorted()                                  // alphabetical sort
            .collect(Collectors.toUnmodifiableList()); // immutable result list

        System.out.println("Eligible emails: " + emails);
        // [alice@test.com, charlie@test.com, dave@test.com]

        // Count employees by age group
        Map<String, Long> ageGroups = employeesFromApi.stream()
            .collect(Collectors.groupingBy(
                e -> e.getAge() < 30 ? "Under 30" : "30 and over",
                Collectors.counting()
            ));
        System.out.println("Age groups: " + ageGroups);
        // {Under 30=3, 30 and over=2}
    }
}

## Where Is This Used in Production?
The Stream API is used in virtually every modern Java backend application. Spring Data's JPA repositories return Lists that are processed with Streams. Jackson uses internal stream-like processing for JSON parsing. Every data transformation pipeline in a microservice — filtering logs, aggregating metrics, transforming API responses — uses Streams.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using a Stream twice:
Stream<String> stream = names.stream();
stream.forEach(System.out::println); // first terminal operation — stream exhausted
stream.count(); // IllegalStateException — stream has already been operated upon

// RIGHT: Create a new stream from the source each time
names.stream().forEach(System.out::println);
names.stream().count();

Mistake 2 — Forgetting a terminal operation (nothing executes):
names.stream()
    .filter(n -> n.startsWith("A"))
    .map(String::toUpperCase); // no terminal op — this does ABSOLUTELY NOTHING

// RIGHT:
names.stream()
    .filter(n -> n.startsWith("A"))
    .map(String::toUpperCase)
    .collect(Collectors.toList()); // now it runs

Mistake 3 — Modifying external state inside a Stream (side effects):
// WRONG: Streams should be stateless — modifying external list inside stream
List<String> results = new ArrayList<>();
names.stream().filter(n -> n.startsWith("A")).forEach(results::add); // technically works but not idiomatic

// RIGHT: Use collect()
List<String> results = names.stream()
    .filter(n -> n.startsWith("A"))
    .collect(Collectors.toList());

## How This Connects to Other Topics
Streams directly use functional interfaces from Topic 18 — every Stream operation takes one. The coding problem (first non-repeating character) has an elegant Stream-based solution. The interview question about the complex stream pipeline (filter employees starting with A, get email, lowercase, distinct, collect to unmodifiable list) is covered exactly in this topic.

## Quick-Reference Cheat Sheet
| Operation       | Type          | Functional Interface | Purpose                        |
|-----------------|---------------|----------------------|--------------------------------|
| filter(pred)    | Intermediate  | Predicate<T>         | Keep elements matching condition|
| map(fn)         | Intermediate  | Function<T, R>       | Transform each element         |
| flatMap(fn)     | Intermediate  | Function<T, Stream<R>>| Transform + flatten            |
| sorted()        | Intermediate  | (Comparator optional)| Sort elements                  |
| distinct()      | Intermediate  | —                    | Remove duplicates (uses equals)|
| limit(n)        | Intermediate  | —                    | Take first n elements          |
| skip(n)         | Intermediate  | —                    | Skip first n elements          |
| forEach(con)    | Terminal      | Consumer<T>          | Action on each element         |
| collect(coll)   | Terminal      | Collector<T, A, R>   | Build collection/map/string    |
| count()         | Terminal      | —                    | Count elements                 |
| findFirst()     | Terminal      | —                    | First element as Optional      |
| anyMatch(pred)  | Terminal      | Predicate<T>         | True if any element matches    |
| reduce(id, fn)  | Terminal      | BinaryOperator<T>    | Aggregate to single value      |


═══════════════════════════════════════════════════
TOPIC 21: Design Patterns — Singleton
═══════════════════════════════════════════════════

## What Is It?
The Singleton pattern ensures that a class has exactly ONE instance throughout the lifetime of the application, and provides a global access point to that instance. Wherever you call getInstance(), you always get back the same object — never a new one.

## Why Does It Exist? (The Problem It Solves)
Some resources should only be created once: a database connection pool, a configuration loader, a logger, a WebDriver instance manager. Creating multiple instances wastes memory, causes inconsistent state (two config loaders might read different files), or produces conflicts (two WebDriver managers trying to own the same browser). Singleton guarantees one shared, controlled instance.

## Where Most People Get Confused
- Thread safety: the naive Singleton is NOT thread-safe. Two threads can both pass the `if (instance == null)` check simultaneously and each create their own instance. The fix is double-checked locking with `volatile`.
- Lazy vs eager initialization: lazy (create on first use) saves memory if the object is never needed. Eager (create at class load time) is simpler and thread-safe without extra locking.
- Bill Pugh Singleton (static inner holder class) is the cleanest solution — it is lazy, thread-safe, and requires no synchronized keyword.
- Singleton is often overused. It introduces global state, which makes code harder to test. In test automation, use it for infrastructure objects (DriverManager, ConfigManager) but avoid it for business-logic objects.

## Mental Model / Analogy
Singleton is like a company's CEO office. No matter how many times you ask "who is the CEO?", the answer always points to one person sitting in one office. The company does not create a new CEO every time you ask — it returns the same existing one. The getInstance() method is the question "who is the CEO?", and the single `instance` field is the one office.

## Core Mechanics (How It Actually Works)

Approach 1 — Eager initialization (simplest, always thread-safe):

public class ConfigManager {

    // Instance created when the class is loaded by JVM — before any thread uses it
    private static final ConfigManager INSTANCE = new ConfigManager();

    private String baseUrl;

    // Private constructor — prevents anyone from calling new ConfigManager()
    private ConfigManager() {
        baseUrl = System.getProperty("base.url", "https://reqres.in");
    }

    // Global access point
    public static ConfigManager getInstance() {
        return INSTANCE; // always the same object
    }

    public String getBaseUrl() { return baseUrl; }
}

// Usage anywhere in the codebase:
String url = ConfigManager.getInstance().getBaseUrl();

Approach 2 — Lazy initialization with double-checked locking (thread-safe, lazy):

public class DriverManager {

    // volatile guarantees all threads see the updated reference immediately
    private static volatile DriverManager instance;

    private org.openqa.selenium.WebDriver driver;

    private DriverManager() {
        // private constructor
    }

    public static DriverManager getInstance() {
        if (instance == null) {                      // first check (no lock — fast path)
            synchronized (DriverManager.class) {    // lock only when needed
                if (instance == null) {              // second check (inside lock — safe)
                    instance = new DriverManager();
                }
            }
        }
        return instance;
    }

    public org.openqa.selenium.WebDriver getDriver() { return driver; }
    public void setDriver(org.openqa.selenium.WebDriver driver) { this.driver = driver; }
}

Approach 3 — Bill Pugh Singleton (best practice — lazy, thread-safe, no synchronized overhead):

public class AppConfig {

    private final String baseUrl;
    private final int timeout;

    private AppConfig() {
        // Load config once
        baseUrl = System.getProperty("base.url", "https://reqres.in");
        timeout = Integer.parseInt(System.getProperty("timeout", "10"));
    }

    // Inner holder class — loaded only when getInstance() is first called
    // JVM class loading guarantees thread safety — no synchronized needed
    private static class Holder {
        private static final AppConfig INSTANCE = new AppConfig();
    }

    public static AppConfig getInstance() {
        return Holder.INSTANCE; // Holder class loads here on first call
    }

    public String getBaseUrl() { return baseUrl; }
    public int getTimeout() { return timeout; }
}

## Real-World Implementation Example
Scenario: A Selenium framework uses a ThreadLocal-based DriverManager Singleton so each parallel test thread gets its own WebDriver instance while sharing one manager object.

public class DriverManager {

    private static final DriverManager INSTANCE = new DriverManager();

    // ThreadLocal — each thread gets its own WebDriver, but they share the DriverManager
    private final ThreadLocal<org.openqa.selenium.WebDriver> driverThread = new ThreadLocal<>();

    private DriverManager() {}

    public static DriverManager getInstance() { return INSTANCE; }

    public void initDriver(String browser) {
        org.openqa.selenium.WebDriver driver;
        if ("chrome".equalsIgnoreCase(browser)) {
            driver = new org.openqa.selenium.chrome.ChromeDriver();
        } else {
            driver = new org.openqa.selenium.firefox.FirefoxDriver();
        }
        driver.manage().window().maximize();
        driverThread.set(driver);
    }

    public org.openqa.selenium.WebDriver getDriver() {
        return driverThread.get(); // returns THIS thread's driver
    }

    public void quitDriver() {
        if (driverThread.get() != null) {
            driverThread.get().quit();
            driverThread.remove(); // clean up to avoid memory leaks
        }
    }
}

// In BaseTest:
// @BeforeMethod public void setUp() { DriverManager.getInstance().initDriver("chrome"); }
// @AfterMethod  public void tearDown() { DriverManager.getInstance().quitDriver(); }
// In any Page Object or Listener:
// WebDriver driver = DriverManager.getInstance().getDriver(); // correct thread's driver

## Where Is This Used in Production?
The Singleton pattern is the backbone of DriverManager in Selenium frameworks, ConfigManager for reading properties files, LoggerFactory.getLogger() in Log4j/SLF4J, Spring's ApplicationContext (effectively a Singleton container), and database connection pools. The Bill Pugh pattern specifically is the recommended implementation in Effective Java by Joshua Bloch.

## Common Mistakes & How to Avoid Them

Mistake 1 — Naive (non-thread-safe) lazy Singleton:
// WRONG: Two threads can both enter this block simultaneously
public static ConfigManager getInstance() {
    if (instance == null) {        // Thread A and Thread B both see null here
        instance = new ConfigManager(); // both create instances — race condition
    }
    return instance;
}

// RIGHT: Use Bill Pugh pattern or double-checked locking with volatile

Mistake 2 — Forgetting volatile in double-checked locking:
// WRONG: Without volatile, the JVM may publish a partially constructed object
private static ConfigManager instance; // non-volatile

// RIGHT:
private static volatile ConfigManager instance; // volatile ensures full visibility

Mistake 3 — Using Singleton for objects that should NOT be shared:
// WRONG: A Singleton test data generator that stores state between tests
// RIGHT: Singleton for STATELESS infrastructure objects (config, driver manager)
//        Regular objects for stateful, per-test data

## How This Connects to Other Topics
The ThreadLocal DriverManager Singleton is referenced in the Selenium POM topic — it is how the ITestListener screenshot captures the correct WebDriver in parallel execution. The `private` constructor connects to the OOP access modifiers topic. The static keyword used for the instance field is covered in the OOP Keywords topic.

## Quick-Reference Cheat Sheet
| Approach                  | Lazy? | Thread-Safe? | Recommended?   |
|---------------------------|-------|--------------|----------------|
| Eager (static final)      | No    | Yes          | Yes (simple)   |
| Lazy (synchronized method)| Yes   | Yes          | OK (slow)      |
| Double-checked + volatile | Yes   | Yes          | Yes            |
| Bill Pugh (inner holder)  | Yes   | Yes          | Best practice  |


═══════════════════════════════════════════════════
TOPIC 22: Design Patterns — Builder
═══════════════════════════════════════════════════

## What Is It?
The Builder pattern constructs a complex object step-by-step. Instead of a constructor with 10 parameters (where you must remember the order and meaning of each), Builder provides a fluent API: `new User.Builder().name("Alice").email("alice@test.com").age(28).build()`. The Builder accumulates the values and creates the final immutable object only when `.build()` is called.

## Why Does It Exist? (The Problem It Solves)
Constructors with many parameters are error-prone and unreadable: `new User("Alice", null, 28, true, "admin", "UTC", null)` — which null is which? Setters fix readability but allow the object to exist in an incomplete, invalid state between calls. Builder solves both: named, optional, chainable parameters, and the object is only created (and validated) at `.build()` — fully formed or not at all.

## Where Most People Get Confused
- The Builder class is usually a static nested class inside the object it builds. This keeps them together and gives Builder access to the outer class's private constructor.
- The `build()` method calls the private constructor of the outer class, passing all accumulated values. The outer class's constructor is `private` — you CANNOT create the object any other way.
- Builder vs setters: setters mutate an already-created object. Builder creates the object once, completely, and then it is immutable. Builder is preferred for value objects that should not change after creation.
- In Rest Assured, `RequestSpecBuilder` is the Builder pattern applied to HTTP request specification — you have been using Builder all along.

## Mental Model / Analogy
Building a custom sandwich at a deli. You tell the staff one step at a time: bread type, meat, cheese, toppings, sauce. None of these steps produce a sandwich yet. When you say "make it" (`.build()`), all your choices are combined into the final sandwich. You cannot eat a half-assembled sandwich (no incomplete object state). You can also easily describe what you want: `sandwich.bread("whole wheat").meat("turkey").cheese("swiss").build()` reads like a sentence.

## Core Mechanics (How It Actually Works)

Standard Builder pattern:

public class User {

    // Outer class fields — all final (immutable once built)
    private final String name;
    private final String email;
    private final int age;
    private final String role;

    // Private constructor — only Builder can call this
    private User(Builder builder) {
        this.name  = builder.name;
        this.email = builder.email;
        this.age   = builder.age;
        this.role  = builder.role;
    }

    public String getName()  { return name; }
    public String getEmail() { return email; }
    public int getAge()      { return age; }
    public String getRole()  { return role; }

    @Override
    public String toString() {
        return "User{name='" + name + "', email='" + email
            + "', age=" + age + ", role='" + role + "'}";
    }

    // Static nested Builder class
    public static class Builder {

        // Required fields
        private final String name;

        // Optional fields with defaults
        private String email = "";
        private int age = 0;
        private String role = "user";

        // Builder constructor takes only the required fields
        public Builder(String name) {
            this.name = name;
        }

        // Each setter returns 'this' for chaining
        public Builder email(String email) {
            this.email = email;
            return this;
        }

        public Builder age(int age) {
            if (age < 0) throw new IllegalArgumentException("Age cannot be negative");
            this.age = age;
            return this;
        }

        public Builder role(String role) {
            this.role = role;
            return this;
        }

        // Validate and create the final immutable object
        public User build() {
            if (name == null || name.isBlank()) {
                throw new IllegalStateException("User name is required");
            }
            return new User(this);
        }
    }
}

// Usage — fluent, readable, no ambiguous positional parameters:
User admin = new User.Builder("Alice")
    .email("alice@test.com")
    .age(28)
    .role("admin")
    .build();

User guest = new User.Builder("Bob")
    .age(22)
    // email and role use defaults
    .build();

System.out.println(admin); // User{name='Alice', email='alice@test.com', age=28, role='admin'}
System.out.println(guest); // User{name='Bob', email='', age=22, role='user'}

// admin.name = "Eve"; // COMPILE ERROR — field is final
// new User("Alice", "a@b.com", 28, "admin"); // COMPILE ERROR — constructor is private

## Real-World Implementation Example
Scenario: A QA builds API test request bodies using Builder, replacing hard-to-read constructors and making test data setup self-documenting.

// Request model — Builder makes it easy to create varied test data
public class CreateUserRequest {

    private final String name;
    private final String job;
    private final String email;

    private CreateUserRequest(Builder b) {
        this.name  = b.name;
        this.job   = b.job;
        this.email = b.email;
    }

    public String getName()  { return name; }
    public String getJob()   { return job; }
    public String getEmail() { return email; }

    public static class Builder {
        private String name;
        private String job  = "QA Engineer";  // sensible default
        private String email = "";

        public Builder name(String name)   { this.name = name;   return this; }
        public Builder job(String job)     { this.job = job;     return this; }
        public Builder email(String email) { this.email = email; return this; }

        public CreateUserRequest build() {
            if (name == null || name.isBlank())
                throw new IllegalStateException("name is required");
            return new CreateUserRequest(this);
        }
    }
}

// Test class — clear, concise test data creation
import io.restassured.RestAssured;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class UserApiTest {

    @Test
    public void createUser_withBuilder_returns201() {
        // Test data is self-documenting — no positional parameter ambiguity
        CreateUserRequest newUser = new CreateUserRequest.Builder()
            .name("Anurag Pandey")
            .job("Senior QA Engineer")
            .email("anurag@test.com")
            .build();

        given()
            .baseUri("https://reqres.in")
            .contentType("application/json")
            .body(newUser)
        .when()
            .post("/api/users")
        .then()
            .statusCode(201)
            .body("name", equalTo("Anurag Pandey"))
            .body("job", equalTo("Senior QA Engineer"));
    }

    @Test
    public void createUser_minimalData_usesDefaults() {
        // Only name required — other fields use Builder defaults
        CreateUserRequest minimalUser = new CreateUserRequest.Builder()
            .name("TestUser")
            .build();

        given()
            .baseUri("https://reqres.in")
            .contentType("application/json")
            .body(minimalUser)
        .when()
            .post("/api/users")
        .then()
            .statusCode(201);
    }
}

// Note: RequestSpecBuilder in Rest Assured IS the Builder pattern:
// RequestSpecification spec = new RequestSpecBuilder()
//     .setBaseUri("https://reqres.in")
//     .setContentType("application/json")
//     .addHeader("Authorization", "Bearer " + token)
//     .build();

## Where Is This Used in Production?
Rest Assured's `RequestSpecBuilder` is Builder. `StringBuilder` in Java is Builder (appending characters, then producing a String with toString()). Lombok's `@Builder` annotation auto-generates the Builder pattern for any class. Spring's `MockMvcRequestBuilders`, `UriComponentsBuilder`, and virtually every fluent API in modern Java use Builder. Google's Guava, Protobuf, and okhttp all use Builder heavily.

## Common Mistakes & How to Avoid Them

Mistake 1 — Putting the Builder as a separate top-level class (loses private constructor access):
// WRONG: Builder in a separate file cannot call the outer class's private constructor
public class UserBuilder { ... } // separate file — cannot access User's private constructor

// RIGHT: Builder is always a static nested class inside the class it builds
public class User {
    private User(Builder b) { ... }
    public static class Builder { ... }
}

Mistake 2 — Forgetting to validate in build():
// WRONG: build() creates User even with null name
public User build() {
    return new User(this); // no validation — silent bad data
}

// RIGHT: validate required fields before creating the object
public User build() {
    if (name == null || name.isBlank())
        throw new IllegalStateException("name is required");
    return new User(this);
}

Mistake 3 — Returning the built object from a setter instead of the Builder:
// WRONG: setter returns User — chain is broken after the first setter
public User name(String name) { this.name = name; return new User(this); }

// RIGHT: setter always returns 'this' (the Builder, not the final object)
public Builder name(String name) { this.name = name; return this; }

## How This Connects to Other Topics
Builder is used directly in Rest Assured (RequestSpecBuilder) and in the Framework Design topic (building ConfigManager, BaseApiClient). The pattern uses OOP concepts: private constructors, static nested classes, method chaining (fluent API). Java Records (the next occurrence) are an alternative to Builder for truly simple, all-required-fields data objects. Lombok @Builder is worth mentioning as the annotation-based auto-generation of this pattern.

## Quick-Reference Cheat Sheet
| Builder Concept          | Implementation Detail                             |
|--------------------------|---------------------------------------------------|
| Outer class constructor  | private — only Builder can call it               |
| Builder constructor      | Takes required fields only                        |
| Builder setter methods   | Return this (Builder) for chaining               |
| build() method           | Validates, then calls outer private constructor   |
| Immutability             | Outer class fields are final — set once by Builder|
| Default values           | Set in Builder field declarations                 |


═══════════════════════════════════════════════════
TOPIC 23: Design Patterns — Factory
═══════════════════════════════════════════════════

## What Is It?
The Factory pattern provides a method (the "factory") that creates and returns objects without the caller needing to know the exact class being instantiated. The caller asks for "a WebDriver for Chrome" — the factory decides which concrete class to create and how to configure it. The caller only works with the interface or superclass type, not the specific implementation.

## Why Does It Exist? (The Problem It Solves)
Without a factory, every place in your code that needs a new ChromeDriver or FirefoxDriver contains `new ChromeDriver(options)` — the specific class name is hardcoded everywhere. When you add a third browser (Edge), you update every one of those places. The factory centralizes object creation: one method, one place to change, and all callers automatically benefit. It also decouples the caller from the concrete class — the caller only knows about the `WebDriver` interface.

## Where Most People Get Confused
- Factory Method vs Abstract Factory: Factory Method is a single method (or class with one creation method) that produces one type of product. Abstract Factory is a family of related factories that produce related products together (e.g., a "Windows UI Factory" that creates Windows-style buttons, checkboxes, and dialogs all at once). For interviews at junior level, focus on the simple Factory Method.
- The factory does NOT use the Builder pattern — it creates complete, ready-to-use objects in one call. Builder assembles objects step by step.
- The returned type is always the INTERFACE or ABSTRACT type (WebDriver, not ChromeDriver) — this is what enforces decoupling.

## Mental Model / Analogy
A car rental company. You walk in and say "I need a 4-door sedan." The rental agent (factory method) decides which specific car model from their fleet fits that request and hands you the keys. You drive the car using its standard interface (steering wheel, pedals) — you do not care if it is a Toyota Corolla or a Honda Civic underneath. The factory made the decision; you just use the result.

## Core Mechanics (How It Actually Works)

Simple Driver Factory for Selenium:

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.firefox.FirefoxDriver;
import org.openqa.selenium.firefox.FirefoxOptions;
import org.openqa.selenium.edge.EdgeDriver;

public class DriverFactory {

    // Factory method — returns WebDriver interface, hides concrete class from caller
    public static WebDriver createDriver(String browser) {
        switch (browser.toLowerCase()) {
            case "chrome":
                ChromeOptions chromeOptions = new ChromeOptions();
                chromeOptions.addArguments("--start-maximized");
                // chromeOptions.addArguments("--headless"); // for CI
                return new ChromeDriver(chromeOptions);

            case "firefox":
                FirefoxOptions firefoxOptions = new FirefoxOptions();
                return new FirefoxDriver(firefoxOptions);

            case "edge":
                return new EdgeDriver();

            default:
                throw new IllegalArgumentException(
                    "Unsupported browser: '" + browser + "'. Supported: chrome, firefox, edge");
        }
    }
}

// Usage in BaseTest — caller works only with WebDriver interface
public class BaseTest {

    protected WebDriver driver;

    @BeforeMethod
    @Parameters("browser")
    public void setUp(String browser) {
        // BaseTest never mentions ChromeDriver or FirefoxDriver directly
        driver = DriverFactory.createDriver(browser);
    }

    @AfterMethod
    public void tearDown() {
        if (driver != null) driver.quit();
    }
}

// testng.xml — switch browser by changing the parameter, no code changes needed:
// <parameter name="browser" value="chrome"/>
// <parameter name="browser" value="firefox"/>

Factory for API client creation:

public interface ApiClient {
    io.restassured.response.Response get(String path);
    io.restassured.response.Response post(String path, Object body);
}

public class AuthorizedClient implements ApiClient {
    private final String token;
    public AuthorizedClient(String token) { this.token = token; }

    @Override
    public io.restassured.response.Response get(String path) {
        return io.restassured.RestAssured.given()
            .header("Authorization", "Bearer " + token)
        .when().get(path);
    }

    @Override
    public io.restassured.response.Response post(String path, Object body) {
        return io.restassured.RestAssured.given()
            .header("Authorization", "Bearer " + token)
            .body(body)
        .when().post(path);
    }
}

public class AnonymousClient implements ApiClient {
    @Override
    public io.restassured.response.Response get(String path) {
        return io.restassured.RestAssured.given().when().get(path);
    }

    @Override
    public io.restassured.response.Response post(String path, Object body) {
        return io.restassured.RestAssured.given().body(body).when().post(path);
    }
}

public class ApiClientFactory {

    public static ApiClient createClient(String type, String token) {
        switch (type.toLowerCase()) {
            case "authorized":   return new AuthorizedClient(token);
            case "anonymous":    return new AnonymousClient();
            default: throw new IllegalArgumentException("Unknown client type: " + type);
        }
    }
}

## Real-World Implementation Example
Scenario: A test uses the DriverFactory to run the same login test on Chrome and Firefox via a TestNG parameter without modifying any test code.

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.testng.Assert;
import org.testng.annotations.*;

public class CrossBrowserLoginTest {

    private WebDriver driver;

    @Parameters("browser")
    @BeforeMethod
    public void setUp(String browser) {
        // Factory creates the right driver — test code is browser-agnostic
        driver = DriverFactory.createDriver(browser);
        driver.get("https://the-internet.herokuapp.com/login");
    }

    @Test
    public void loginWithValidCredentials() {
        driver.findElement(By.id("username")).sendKeys("tomsmith");
        driver.findElement(By.id("password")).sendKeys("SuperSecretPassword!");
        driver.findElement(By.cssSelector("button[type='submit']")).click();

        Assert.assertTrue(
            driver.getCurrentUrl().contains("/secure"),
            "Login failed on browser: " + driver.getClass().getSimpleName()
        );
    }

    @AfterMethod
    public void tearDown() {
        if (driver != null) driver.quit();
    }
}

// testng.xml runs the test twice — once per browser:
// <test name="Chrome"> <parameter name="browser" value="chrome"/> </test>
// <test name="Firefox"> <parameter name="browser" value="firefox"/> </test>

## Where Is This Used in Production?
`DriverFactory` is the standard pattern in every professional Selenium framework. `LoggerFactory.getLogger()` in SLF4J is a factory. `Calendar.getInstance()` in Java is a factory. `DocumentBuilderFactory` in JAXP is a factory. Spring's `BeanFactory` is the framework-level factory that creates all application beans. Every IoC container is conceptually a factory.

## Common Mistakes & How to Avoid Them

Mistake 1 — Returning the concrete type instead of the interface:
// WRONG: Caller is now coupled to ChromeDriver specifically
public static ChromeDriver createDriver() { return new ChromeDriver(); }

// RIGHT: Return the interface — caller only knows WebDriver
public static WebDriver createDriver(String browser) { ... }

Mistake 2 — Not handling unsupported input:
// WRONG: Returns null silently for unknown browser
public static WebDriver createDriver(String browser) {
    if ("chrome".equals(browser)) return new ChromeDriver();
    return null; // NullPointerException later — hard to debug
}

// RIGHT: Throw immediately with a clear message
default: throw new IllegalArgumentException("Unsupported browser: " + browser);

Mistake 3 — Putting test configuration logic inside test classes:
// WRONG: Every test class has its own if-else for browser selection
@BeforeMethod
public void setUp() {
    if (System.getProperty("browser").equals("chrome")) driver = new ChromeDriver();
    else driver = new FirefoxDriver();
}

// RIGHT: Delegate to DriverFactory — one place to add/change browser logic

## How This Connects to Other Topics
Factory uses the WebDriver interface — connecting to OOP Concepts (interface + runtime polymorphism). The testng.xml `@Parameters` bridge connects Factory to the TestNG topic. In the API Framework Design topic, a client factory can create authorized vs anonymous API clients for positive/negative testing. The Factory pattern is one of the three "creational" patterns alongside Singleton and Builder.

## Quick-Reference Cheat Sheet
| Factory Concept        | Implementation Detail                                     |
|------------------------|-----------------------------------------------------------|
| Factory method returns | Interface/abstract type — never concrete class           |
| Caller knows           | Interface only (WebDriver, ApiClient)                     |
| Factory knows          | Which concrete class to instantiate and how to configure |
| Switch on type         | String parameter (browser name, env name, role) decides  |
| Default case           | Always throw IllegalArgumentException — fail clearly     |
| testng.xml integration | @Parameters feeds browser/type value to factory method   |


═══════════════════════════════════════════════════
TOPIC 24: SOLID Principles
═══════════════════════════════════════════════════

## What Is It?
SOLID is an acronym for five object-oriented design principles that guide you toward code that is easy to extend, maintain, and test. Each letter stands for one principle: Single Responsibility (S), Open/Closed (O), Liskov Substitution (L), Interface Segregation (I), Dependency Inversion (D). They are not rules you enforce with the compiler — they are judgment calls you make during design to avoid common structural problems that show up as maintenance nightmares later.

## Why Does It Exist? (The Problem It Solves)
Without SOLID, classes grow to handle dozens of responsibilities, changes in one feature break unrelated features, and tests become impossible because every class depends on concrete implementations that cannot be swapped out. SOLID principles were formalized by Robert C. Martin (Uncle Bob) as a distillation of patterns that distinguish clean, professional code from tangled, fragile code.

## Where Most People Get Confused
- SRP is misunderstood as "a class should only have one method." It actually means a class should have only one REASON TO CHANGE — one stakeholder whose requirements drive its evolution. A UserService that handles login, profile updates, and email sending has three different owners who can demand changes independently — that violates SRP.
- OCP says "open for extension, closed for modification." This does NOT mean you never modify code. It means design classes so new behavior can be added through subclassing or composition WITHOUT editing the existing class. Adding a new browser to DriverFactory should not require modifying existing factory logic — it should extend it.
- LSP is violated when a subclass overrides a method and makes it do LESS or behave DIFFERENTLY than the parent promised. The classic example: a Square subclass of Rectangle that overrides setWidth() and setHeight() to keep them equal — it BREAKS the Rectangle contract that width and height are independent.
- ISP: do not force a class to implement methods it does not need. A large interface with 10 methods forces all implementors to provide all 10 even if they only use 3.
- DIP: high-level classes (business logic) should depend on ABSTRACTIONS (interfaces), not on low-level classes (concrete implementations). This is what makes code testable — you can swap a real database with a mock because both implement the same interface.

## Mental Model / Analogy
SOLID is like the rules of good carpentry. SRP: each tool does one thing — a hammer does not drill. OCP: you can add new tool attachments without redesigning the base tool. LSP: every drill bit that fits the chuck must spin the same way — a bit that spins backwards breaks the contract. ISP: do not buy a multi-tool with 40 attachments when you only ever use 3 — pay for what you use. DIP: your carpentry workshop has power sockets (interfaces) on the walls — any approved device (concrete class) can plug in; the wall does not care what the device is.

## Core Mechanics (How It Actually Works)

S — Single Responsibility Principle (one reason to change):

// WRONG: This class handles HTTP requests AND JSON parsing AND file writing
public class BadUserService {
    public String fetchUserFromApi(int id) { /* HTTP call */ return ""; }
    public User parseJson(String json) { /* Jackson parsing */ return null; }
    public void writeToFile(User user) { /* File I/O */ return; } // 3 reasons to change
}

// RIGHT: Split into focused classes
public class UserApiClient {
    public String fetchUser(int id) { /* HTTP only */ return ""; }
}

public class UserJsonParser {
    public User parse(String json) { /* Parsing only */ return null; }
}

public class UserFileWriter {
    public void write(User user, String path) { /* File I/O only */ }
}

O — Open/Closed Principle (extend without modifying):

// WRONG: Adding new report format requires modifying existing class
public class ReportGenerator {
    public void generate(String format) {
        if ("html".equals(format)) { /* html logic */ }
        else if ("pdf".equals(format)) { /* pdf logic */ }
        // Adding "csv" means MODIFYING this class — violates OCP
    }
}

// RIGHT: Define an interface, add new formats by adding new classes
public interface ReportFormat {
    void generate(String data);
}

public class HtmlReport implements ReportFormat {
    public void generate(String data) { /* html only */ }
}

public class PdfReport implements ReportFormat {
    public void generate(String data) { /* pdf only */ }
}

// Adding CsvReport means adding a NEW class — existing classes untouched
public class CsvReport implements ReportFormat {
    public void generate(String data) { /* csv logic */ }
}

L — Liskov Substitution Principle (subtypes must honor the parent's contract):

// Classic LSP violation:
class Rectangle {
    protected int width, height;
    public void setWidth(int w)  { this.width = w; }
    public void setHeight(int h) { this.height = h; }
    public int area() { return width * height; }
}

// Square forces width == height — VIOLATES Rectangle's contract
class Square extends Rectangle {
    @Override
    public void setWidth(int w)  { this.width = this.height = w; } // breaks contract!
    @Override
    public void setHeight(int h) { this.width = this.height = h; } // breaks contract!
}

// Code that works with Rectangle breaks when given a Square:
Rectangle r = new Square();
r.setWidth(5);
r.setHeight(10);
System.out.println(r.area()); // Expected 50, got 100 — LSP violated

// RIGHT: Square and Rectangle should not share an inheritance hierarchy
// Use a Shape interface that both implement independently

I — Interface Segregation Principle (no client should be forced to implement unused methods):

// WRONG: Fat interface forces all implementors to implement all methods
public interface AllInOneApiClient {
    void get(String path);
    void post(String path, Object body);
    void uploadFile(String path, java.io.File file);  // not all clients upload files
    void downloadFile(String path, String dest);       // not all clients download
    void streamResponse(String path);                  // not all clients need streaming
}

// RIGHT: Segregated interfaces — implement only what you need
public interface ReadableClient {
    void get(String path);
}

public interface WriteableClient {
    void post(String path, Object body);
}

public interface FileClient {
    void uploadFile(String path, java.io.File file);
    void downloadFile(String path, String dest);
}

// UserApiTest only needs ReadableClient and WriteableClient
// FileUploadTest implements FileClient

D — Dependency Inversion Principle (depend on abstractions, not concretions):

// WRONG: UserService directly creates (and is tightly coupled to) a concrete class
public class UserService {
    private final MySqlUserRepository repo = new MySqlUserRepository(); // concrete!

    public User getUser(int id) { return repo.findById(id); }
}
// Cannot test UserService without a real MySQL database

// RIGHT: Depend on the interface — inject the concrete class from outside
public interface UserRepository {
    User findById(int id);
}

public class UserService {
    private final UserRepository repo; // interface — not concrete class

    public UserService(UserRepository repo) { // inject via constructor
        this.repo = repo;
    }

    public User getUser(int id) { return repo.findById(id); }
}

// In tests: inject a mock or in-memory implementation
// UserService service = new UserService(new InMemoryUserRepository());
// In production: inject MySqlUserRepository via Spring @Autowired

## Real-World Implementation Example
Scenario: A test automation framework applies DIP so tests can run against either a real API or a WireMock stub without changing test code.

// Abstraction (interface)
public interface UserApiClient {
    io.restassured.response.Response getUser(int id);
    io.restassured.response.Response createUser(Object body);
}

// Real implementation (hits actual API)
public class RealUserApiClient implements UserApiClient {
    public io.restassured.response.Response getUser(int id) {
        return io.restassured.RestAssured.given()
            .baseUri("https://reqres.in").pathParam("id", id)
            .when().get("/api/users/{id}");
    }
    public io.restassured.response.Response createUser(Object body) {
        return io.restassured.RestAssured.given()
            .baseUri("https://reqres.in").contentType("application/json").body(body)
            .when().post("/api/users");
    }
}

// Test — depends on interface, not on RealUserApiClient
public class UserApiTest {

    private final UserApiClient client;

    // Constructor injection — swap implementation without changing test
    public UserApiTest() {
        // In CI: use RealUserApiClient. In isolation: use WireMockUserApiClient
        this.client = new RealUserApiClient();
    }

    @Test
    public void getUser_validId_returns200() {
        client.getUser(2).then().statusCode(200);
    }
}

## Where Is This Used in Production?
SOLID is the foundation of every well-designed Java codebase. Spring Framework is built on DIP (dependency injection via @Autowired). The Strategy pattern (used in Selenium for locator strategies) is an application of OCP. Test doubles (mocks, stubs) only work because of DIP — you can inject them because the code depends on interfaces. Every code review at a professional company checks for SOLID violations.

## Common Mistakes & How to Avoid Them

Mistake 1 — Mistaking SRP for "one method per class":
// A class CAN have many methods and still follow SRP
// The test: "how many different people/roles might ask this class to change?"
// If the answer is more than one, it probably violates SRP

Mistake 2 — Applying OCP dogmatically to every line:
// Not every class needs to be extendable
// Apply OCP where the code is LIKELY to need new variants: drivers, clients, reporters
// Do not over-engineer utility classes or simple data classes

Mistake 3 — Constructor injection vs field injection confusion:
// Both DIP-compliant, but constructor injection is preferred for testability
// Constructor injection: dependency is explicit, required, visible, and mockable in tests
// Field injection (@Autowired on a field): hides dependencies, harder to test without Spring

## How This Connects to Other Topics
DIP is what makes the WireMock mocking approach in the API Framework Design topic work cleanly. The DriverFactory in the Factory pattern topic is an application of OCP — adding a new browser extends the factory without modifying existing cases. The BaseApiClient → UserClient hierarchy in the framework design topic applies SRP (base handles shared setup, specific client handles endpoint logic). Clean Code principles (the next topic) are the natural complement to SOLID.

## Quick-Reference Cheat Sheet
| Principle | Letter | One-Line Rule                                             |
|-----------|--------|-----------------------------------------------------------|
| SRP       | S      | One class, one reason to change                           |
| OCP       | O      | Extend by adding new code; do not modify existing code    |
| LSP       | L      | Subclasses must honor the contract of the parent class    |
| ISP       | I      | Clients should not be forced to implement unused methods  |
| DIP       | D      | Depend on interfaces, not on concrete implementations     |


═══════════════════════════════════════════════════
TOPIC 25: Clean Code — DRY, KISS, YAGNI and Code Review
═══════════════════════════════════════════════════

## What Is It?
Clean Code is the practice of writing code that other humans — including your future self six months from now — can read, understand, and modify with confidence. DRY (Don't Repeat Yourself) says every piece of knowledge or logic should exist in one place. KISS (Keep It Simple, Stupid) says the simplest solution that works is the right one. YAGNI (You Aren't Gonna Need It) says do not add code for requirements that do not exist yet. A code review is a structured process where teammates read your code before it is merged, catching bugs, design issues, and style problems early.

## Why Does It Exist? (The Problem It Solves)
In the short term, writing the same logic twice seems faster. In the long term, when the logic needs to change, you update it in 20 places and miss 3 — silent bugs enter production. Overly clever code saves 2 lines but costs the next developer 2 hours of reading. Premature feature additions grow the codebase with dead code that nobody maintains. Code reviews catch all of this before it reaches the main branch.

## Where Most People Get Confused
- DRY does not mean "eliminate all duplication at any cost." Two nearly identical test methods that test different scenarios are acceptable duplication — they change for different reasons. DRY applies to LOGIC and KNOWLEDGE, not necessarily test structure.
- KISS does not mean "write dumbed-down code." It means prefer the solution with fewer moving parts. A recursive algorithm that nobody on your team can debug in production is not KISS, even if it is theoretically elegant.
- YAGNI is frequently violated in frameworks — "I'll add a retry mechanism just in case." If there is no current requirement for it, add it when the need arises. Premature abstractions are harder to remove than premature features.
- "Clean" is relative to your team and context. The real definition is: code that another developer can understand without asking the author to explain it.

## Mental Model / Analogy
Clean code is like a well-organized kitchen. DRY: spices are stored in one place — you do not have duplicate jars of salt scattered across the counter. KISS: use a knife, not a multi-attachment food processor with 15 steps, to chop one onion. YAGNI: do not buy a commercial-grade oven for a home kitchen because you "might someday cater a wedding." Code review is the sous-chef reviewing the recipe before service — catching errors before the dish reaches the table.

## Core Mechanics (How It Actually Works)

DRY — eliminate logic duplication:

// WRONG: Same base URL and content type set up in three different test classes
public class UserApiTest {
    @BeforeClass
    public void setup() {
        RestAssured.baseURI = "https://reqres.in";
        RestAssured.baseURI = "https://reqres.in"; // repeated in every class
    }
}

public class OrderApiTest {
    @BeforeClass
    public void setup() {
        RestAssured.baseURI = "https://reqres.in"; // same code again
    }
}

// RIGHT: One BaseTest class — every test class inherits it
public class BaseTest {
    protected RequestSpecification spec;

    @BeforeClass
    public void globalSetup() {
        spec = new RequestSpecBuilder()
            .setBaseUri("https://reqres.in")
            .setContentType("application/json")
            .build();
    }
}

public class UserApiTest extends BaseTest { /* uses inherited spec */ }
public class OrderApiTest extends BaseTest { /* same spec — no duplication */ }

KISS — prefer simple, readable solutions:

// WRONG: Clever one-liner that requires 5 minutes to parse
List<String> emails = users.stream().filter(u -> u != null && u.getEmail() != null
    && !u.getEmail().isEmpty() && u.getAge() >= 18).map(u -> u.getEmail().toLowerCase()
    .trim()).distinct().sorted().collect(java.util.stream.Collectors.toList());

// RIGHT: Same logic broken into readable steps
List<String> emails = users.stream()
    .filter(Objects::nonNull)                     // remove null users
    .filter(u -> u.getEmail() != null
              && !u.getEmail().isEmpty())          // remove empty emails
    .filter(u -> u.getAge() >= 18)                // age filter
    .map(u -> u.getEmail().toLowerCase().trim())  // normalize
    .distinct()                                   // deduplicate
    .sorted()                                     // alphabetical
    .collect(Collectors.toList());

YAGNI — build only what is needed now:

// WRONG: Writing a full plugin system for a framework that has one reporter
public interface ReportPlugin { ... }
public class PluginRegistry { ... }
public class PluginLoader { ... }
// 300 lines of infrastructure for a requirement that may never exist

// RIGHT: Write the one Allure reporter you need today
// Extract the plugin system when you actually have a second reporter requirement

Naming — variables, methods, and classes should be self-documenting:

// WRONG: Meaningless names
int a = response.jsonPath().getInt("b");
if (a > c) { doX(); }

// RIGHT: Names tell you what the code does without a comment
int actualStatusCode = response.jsonPath().getInt("statusCode");
if (actualStatusCode > HTTP_OK_THRESHOLD) { logFailureAndRetry(); }

// Method names: start with a verb, describe what it does
// WRONG: userCheck(), data(), process()
// RIGHT: validateUserEmail(), extractResponseBody(), retryOnTimeout()

Code Review Checklist for QA Automation Code:

1. Does this test assert one specific behavior? (one logical assertion group per test)
2. Is the test name descriptive? (methodName_scenario_expectedOutcome pattern)
3. Are locators/endpoints centralized? (POM or client class, not inline in tests)
4. Is there any Thread.sleep()? (replace with explicit wait)
5. Is the base URL hardcoded? (should come from ConfigManager)
6. Does this test clean up after itself? (driver.quit(), test data removal)
7. Are there any @Test with dependsOnMethods that could cascade failures silently?
8. Is there duplicate setup logic that belongs in @BeforeClass or BaseTest?
9. Does every assertion have a failure message? (Assert.assertEquals(actual, expected, "message"))
10. Is the code readable by someone who did not write it? (the ultimate test)

## Real-World Implementation Example
Scenario: A QA refactors a poorly-written test class applying DRY, KISS, and clean naming conventions, then documents what a code review would catch.

// BEFORE — violates DRY, KISS, naming conventions
public class BadTest {
    @Test
    public void t1() throws Exception {
        Thread.sleep(2000); // KISS violation: Thread.sleep instead of explicit wait
        var r = given().baseUri("https://reqres.in").get("/api/users/2"); // inline URL — DRY violation
        assert r.statusCode() == 200;
    }

    @Test
    public void t2() throws Exception {
        Thread.sleep(2000);
        var r = given().baseUri("https://reqres.in").get("/api/users/3"); // same URL again — DRY violation
        assert r.statusCode() == 200;
    }
}

// AFTER — DRY, KISS, clean names, assertions with messages
public class UserApiTest extends BaseTest { // BaseTest holds spec — DRY

    @Test(dataProvider = "userIds", dataProviderClass = TestData.class)
    public void getUser_byId_shouldReturn200(int userId) {
        // Explicit wait not needed for API tests; meaningful name describes behavior
        given(spec)
            .pathParam("id", userId)
        .when()
            .get("/api/users/{id}")
        .then()
            .statusCode(200); // assertion in one line — KISS
    }
}

// Code review would catch in the "before" version:
// - "t1", "t2" — meaningless names
// - Thread.sleep() — fragile synchronization
// - Inline base URL repeated — DRY violation
// - No assertion message — hard to diagnose failure
// - "var r" — meaningless variable name
// - Exception declared but not meaningful here

## Where Is This Used in Production?
Every professional code review process checks for DRY violations (copy-pasted logic), KISS violations (overly complex implementations), and YAGNI violations (unused abstractions). Google's code review guidelines, Thoughtworks Technology Radar, and Martin Fowler's "Refactoring" book all formalize these principles. SonarQube code quality tools automatically flag DRY violations (duplicated blocks) and complexity violations (KISS).

## Common Mistakes & How to Avoid Them

Mistake 1 — DRY applied to test STRUCTURE rather than test LOGIC:
// WRONG: Combining two different scenarios into one "DRY" test method
@Test
public void testLoginAndLogout() {
    // tests two separate behaviors — failure message will be ambiguous
}

// RIGHT: Duplicate test METHOD structure is acceptable — share SETUP logic only
@Test public void validLogin_redirectsToDashboard() { ... }
@Test public void logout_redirectsToLoginPage() { ... }

Mistake 2 — KISS misread as "always use the shortest code":
// WRONG: "Short" regex that nobody can maintain
String cleaned = input.replaceAll("(?i)[^a-z0-9._%+\\-@]", "");

// RIGHT: Use a well-named helper that encapsulates the complexity
String cleaned = EmailValidator.sanitize(input);
// Implementation is still the regex — but hidden behind a readable name

Mistake 3 — Not including a failure message in assertions:
// WRONG: Failure says "expected [200] but got [404]" — no context
Assert.assertEquals(response.getStatusCode(), 200);

// RIGHT: Failure says "GET /api/users/999 — expected 200 but got 404"
Assert.assertEquals(response.getStatusCode(), 200,
    "GET /api/users/" + userId + " returned unexpected status");

## How This Connects to Other Topics
DRY in test automation is implemented through BaseTest (shared setup), RequestSpecification (shared spec), and Page Object Model (shared locators and actions). SOLID principles (the previous topic) and Clean Code principles reinforce each other — SRP is a formal statement of DRY at the class level. The code review checklist covers every automation-specific concern introduced in the Selenium, TestNG, and API testing topics.

## Quick-Reference Cheat Sheet
| Principle | Full Name                     | Core Rule                                      |
|-----------|-------------------------------|------------------------------------------------|
| DRY       | Don't Repeat Yourself         | Every piece of logic exists in exactly one place|
| KISS      | Keep It Simple, Stupid        | Choose the simplest solution that works        |
| YAGNI     | You Aren't Gonna Need It      | Build only what is required now                |
| Clean naming| —                           | Name = intent; no comments needed              |

Code Review Red Flags for Automation:
- Thread.sleep() anywhere
- Hardcoded URLs or credentials
- Missing assertion messages
- Copy-pasted setup across test classes
- Test method names like "test1", "testA", "tc001"
- findElement() calls directly in test methods (should be in Page Objects)
- @Test(dependsOnMethods) chains more than one level deep
