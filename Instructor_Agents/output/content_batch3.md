
═══════════════════════════════════════════════════
TOPIC 11: OOP Keywords — static, final, super, Access Modifiers
═══════════════════════════════════════════════════

## What Is It?
These four keywords control visibility (access modifiers), class-level vs instance-level membership (static), immutability and inheritance prevention (final), and parent class access (super). Together they are the building blocks every Java developer uses daily.

## Why Does It Exist? (The Problem It Solves)
Without access modifiers, every field and method would be visible everywhere — a maintenance nightmare. Without static, you would need to create an object just to call a utility method. Without final, no way to prevent someone from accidentally changing a constant or subclassing a security-critical class. Without super, no way to call a parent's overridden method or constructor.

## Where Most People Get Confused
- static belongs to the CLASS, not to any particular object. One copy exists for the entire application. Changing it in one object changes it for all objects — often unexpected.
- A static method CANNOT access instance (non-static) fields directly because static has no "this" context.
- final on a VARIABLE: the reference cannot be reassigned. BUT if the variable is an object or array, the object's internal state CAN still be changed.
- final on a METHOD: cannot be overridden by subclasses.
- final on a CLASS: cannot be subclassed (e.g., String is final).
- Is a static inner class possible? YES — a static nested class exists at the class level, with no access to outer instance members. It is frequently confused with a regular inner class.
- Default access (no modifier) = package-private. Accessible within the same package, but NOT accessible from a subclass in a DIFFERENT package.
- Static blocks run BEFORE main() and before any constructor. They run only once when the class is first loaded.

## Mental Model / Analogy
static = a notice board in the office. Every employee (object) sees the same notice board. If one person changes the notice, everyone sees the update. Instance variables = each employee's personal desk — private to each person.
final = laminated document. You can read it (access the value) but you cannot write on it (reassign).
Access modifiers = building security levels. private = your office desk (only you). protected = your floor (you + colleagues in same department + visiting family). default = the building (everyone in the same company). public = the street (everyone).

## Core Mechanics (How It Actually Works)

STATIC KEYWORD:
public class Counter {
    private static int count = 0; // one shared copy across ALL Counter objects

    public Counter() {
        count++;              // each new object increments the shared counter
    }

    public static int getCount() { // static method — called on class, not on object
        return count;
    }
    // public int getCount() would also work but calling it on null would crash
}

Counter c1 = new Counter();
Counter c2 = new Counter();
Counter c3 = new Counter();
System.out.println(Counter.getCount()); // 3 — called on class, not on instance

What can be static:
- static variable (class variable)
- static method
- static block (runs once when class loads)
- static nested class (inner class without outer instance access)

Static block execution order:
public class Demo {
    static {
        System.out.println("Static block runs first"); // before main()
    }
    public static void main(String[] args) {
        System.out.println("main() runs second");
    }
}
// Output:
// Static block runs first
// main() runs second

FINAL KEYWORD:
// final variable — cannot reassign the reference
final int MAX_SIZE = 100;
MAX_SIZE = 200; // COMPILE ERROR

// final reference to an object — object's state CAN change
final int[] arr = {1, 2, 3};
arr[0] = 99;   // OK — modifying element, not reassigning the reference
arr = new int[]{4, 5, 6}; // COMPILE ERROR — cannot reassign the array reference

// final method — cannot be overridden
public class Parent {
    public final void secureMethod() { System.out.println("Cannot be overridden"); }
}
public class Child extends Parent {
    @Override
    public void secureMethod() { } // COMPILE ERROR
}

// final class — cannot be subclassed
public final class ImmutableConfig { ... }
public class ExtendedConfig extends ImmutableConfig { } // COMPILE ERROR

SUPER KEYWORD:
public class Animal {
    String name;
    public Animal(String name) { this.name = name; }
    public void eat() { System.out.println(name + " eats"); }
}

public class Dog extends Animal {
    public Dog(String name) {
        super(name);          // calls Animal's constructor — MUST be first line
    }

    @Override
    public void eat() {
        super.eat();          // calls Animal's eat() first
        System.out.println(name + " also chews"); // then adds its own behavior
    }
}

ACCESS MODIFIERS (in increasing order of visibility):
| Modifier    | Same Class | Same Package | Subclass (diff pkg) | Everywhere |
|-------------|------------|--------------|---------------------|------------|
| private     | YES        | NO           | NO                  | NO         |
| default     | YES        | YES          | NO                  | NO         |
| protected   | YES        | YES          | YES                 | NO         |
| public      | YES        | YES          | YES                 | YES        |

## Real-World Implementation Example
Scenario: A test framework uses static for shared configuration, final for constants, and a base class using super() for common initialization.

public class TestConfig {
    // static final = a constant shared across the entire application
    public static final String BASE_URL = "https://reqres.in/api";
    public static final int TIMEOUT_SECONDS = 10;

    // static variable — tracks total tests executed across all classes
    private static int totalTestsRun = 0;

    // static method — utility, no instance needed
    public static void incrementTestCount() {
        totalTestsRun++;
    }

    public static int getTotalTestsRun() {
        return totalTestsRun;
    }
}

// Usage — no object creation needed for static access
String url = TestConfig.BASE_URL;              // access via class name
TestConfig.incrementTestCount();               // call static method

// super() in test framework base class
public abstract class BaseTest {
    protected io.restassured.specification.RequestSpecification spec;
    private String environment;

    public BaseTest(String environment) {
        this.environment = environment;
        // initialize the spec based on environment
        this.spec = new io.restassured.builder.RequestSpecBuilder()
                        .setBaseUri(TestConfig.BASE_URL)
                        .build();
    }
}

public class UserApiTest extends BaseTest {
    public UserApiTest() {
        super("QA");  // calls BaseTest constructor — must be first line
    }
}

## Common Mistakes & How to Avoid Them

Mistake 1 — Modifying a static variable through an instance reference:
Counter c1 = new Counter();
c1.count = 0; // MISLEADING — looks like you are changing c1's count
              // but count is static — you are changing the class-level value!
// RIGHT: Always use class name for static access
Counter.count = 0; // clear intent

Mistake 2 — Expecting final to make an object immutable:
final List<String> names = new ArrayList<>();
names = new ArrayList<>(); // COMPILE ERROR — cannot reassign
names.add("Anurag");       // OK — the List object itself is mutable

Mistake 3 — Forgetting super() in constructors:
public class Dog extends Animal {
    public Dog(String name) {
        // If you do not call super(), Java implicitly calls super() (no-arg)
        // But if Animal has no no-arg constructor, this is a COMPILE ERROR
        this.name = name; // ERROR if Animal does not have a default constructor
    }
}
// RIGHT: explicitly call super() with the right arguments

## How This Connects to Other Topics
The static keyword connects to the Singleton pattern — the single instance is stored in a static variable. final on a class connects to String being immutable (String is final). super() connects to the Constructor discussion in Abstract Classes. Access modifiers are directly tested in the Method Overriding topic (an overriding method cannot reduce visibility).

## Quick-Reference Cheat Sheet
| Keyword    | Applied To   | Meaning                                      |
|------------|--------------|----------------------------------------------|
| static     | variable     | One shared copy for all objects              |
| static     | method       | Callable without object, no "this"           |
| static     | block        | Runs once at class load, before main()       |
| static     | nested class | Nested class with no outer instance access   |
| final      | variable     | Cannot reassign the reference/value          |
| final      | method       | Cannot be overridden                         |
| final      | class        | Cannot be subclassed                         |
| super      | constructor  | Calls parent constructor (must be line 1)    |
| super      | method       | Calls parent's version of overridden method  |


═══════════════════════════════════════════════════
TOPIC 12: Exception Handling
═══════════════════════════════════════════════════

## What Is It?
An exception is an unexpected event that disrupts the normal flow of a program. Java's exception handling mechanism lets you detect these events (try block), react to them (catch block), clean up resources regardless of outcome (finally block), and communicate to callers that a method might throw (throws keyword). A custom exception is a user-defined exception class that carries domain-specific meaning.

## Why Does It Exist? (The Problem It Solves)
Without exception handling, when something goes wrong (file not found, network timeout, null value), the program crashes with an unhelpful stack trace. Exception handling lets you catch the problem, log a meaningful message, attempt recovery, and continue execution — or fail gracefully with a clear error message.

## Where Most People Get Confused
- Checked vs Unchecked is a compiler enforcement difference: checked exceptions MUST be handled (try-catch) or declared (throws) — the compiler will not compile if you skip this. Unchecked exceptions (RuntimeException subclasses) are optional to handle.
- throws in the method signature does NOT handle the exception. It only declares "this method might throw this exception." The caller's responsibility is to handle it.
- throw (without s) actually THROWS an exception object right now. throws (with s) is a declaration in the method signature.
- finally ALWAYS runs, even if a return statement is inside try or catch.
- The exception hierarchy: Throwable → Error | Exception → RuntimeException. Error is for JVM-level problems (OutOfMemoryError) — do NOT catch Error.
- Why extend RuntimeException for custom exceptions? Because if you extend Exception (checked), every caller is forced to handle it — even places that do not care. RuntimeException gives callers the CHOICE.

## Mental Model / Analogy
The try block is an experiment you know might go wrong. The catch block is your contingency plan ("if the experiment fails THIS way, do THIS"). finally is the cleanup crew that comes in regardless of whether the experiment succeeded or exploded. throws is a warning label on the experiment kit: "this kit might explode." The custom exception is giving a specific name to the type of explosion so responders know exactly what happened.

## Core Mechanics (How It Actually Works)

Exception Hierarchy (simplified):
Throwable
├── Error                        (JVM-level: OutOfMemoryError, StackOverflowError — do NOT catch)
└── Exception
    ├── Checked Exceptions       (IOException, SQLException — compiler enforces handling)
    └── RuntimeException
        └── Unchecked Exceptions (NullPointerException, ArrayIndexOutOfBoundsException,
                                  IllegalArgumentException — handling is optional)

try-catch-finally:
public void readFile(String path) {
    try {
        // code that might throw
        java.io.FileReader reader = new java.io.FileReader(path);
    } catch (java.io.FileNotFoundException e) {
        // handle ONE specific exception type
        System.out.println("File not found: " + path);
    } catch (Exception e) {
        // broader fallback — catches any exception not caught above
        System.out.println("Unexpected error: " + e.getMessage());
    } finally {
        // ALWAYS runs — use for cleanup (close connections, files, drivers)
        System.out.println("Cleanup complete");
    }
}

throw vs throws:
// throws in signature — tells callers this method might throw IOException
public void connectToDatabase() throws java.sql.SQLException {
    throw new java.sql.SQLException("Connection refused"); // actually throwing it
}

// Caller must handle because it is checked:
try {
    connectToDatabase();
} catch (java.sql.SQLException e) {
    System.out.println("DB error: " + e.getMessage());
}

Custom Exception:
// Best practice: extend RuntimeException (unchecked) unless callers MUST handle it
public class InvalidTokenException extends RuntimeException {

    private int statusCode;

    public InvalidTokenException(String message) {
        super(message);           // passes message to RuntimeException
    }

    public InvalidTokenException(String message, int statusCode) {
        super(message);           // super() MUST be first
        // Code AFTER super() runs when the exception object is created
        this.statusCode = statusCode;
    }

    public int getStatusCode() { return statusCode; }
}

// Throwing the custom exception
public String extractToken(String jsonResponse) {
    if (jsonResponse == null || jsonResponse.isEmpty()) {
        throw new InvalidTokenException("Login response was empty", 401);
    }
    return jsonResponse; // simplified
}

// Catching it
try {
    String token = extractToken(null);
} catch (InvalidTokenException e) {
    System.out.println("Auth failed: " + e.getMessage()); // "Auth failed: Login response was empty"
    System.out.println("Status: " + e.getStatusCode());   // "Status: 401"
}

## Syntax / API Reference

// Multi-catch (Java 7+) — handle multiple exception types in one block
try {
    // risky code
} catch (IOException | SQLException e) {
    System.out.println("I/O or DB error: " + e.getMessage());
}

// Try-with-resources (Java 7+) — auto-closes resources implementing AutoCloseable
try (java.io.BufferedReader br = new java.io.BufferedReader(new java.io.FileReader("file.txt"))) {
    String line = br.readLine();
} // br.close() is called automatically, even if an exception occurs

## Real-World Implementation Example
Scenario: A QA framework throws a custom exception when an API login fails, instead of letting a NullPointerException propagate from a failed token extraction.

// Custom exception for API authentication failures
public class ApiAuthException extends RuntimeException {
    private int httpStatusCode;

    public ApiAuthException(String message, int httpStatusCode) {
        super(message);
        this.httpStatusCode = httpStatusCode;
    }

    public int getHttpStatusCode() { return httpStatusCode; }
}

// Login utility that throws the custom exception
public class AuthUtils {

    public static String login(String email, String password) {
        io.restassured.response.Response response =
            io.restassured.RestAssured
                .given()
                .contentType("application/json")
                .body("{\"email\":\"" + email + "\",\"password\":\"" + password + "\"}")
                .when()
                .post("https://reqres.in/api/login");

        int status = response.getStatusCode();

        if (status != 200) {
            // Throw meaningful custom exception instead of returning null
            throw new ApiAuthException(
                "Login failed for user: " + email + ". Server returned: " + status,
                status
            );
        }

        String token = response.jsonPath().getString("token");
        if (token == null || token.isEmpty()) {
            throw new ApiAuthException("Login succeeded but no token in response", status);
        }

        return token;
    }
}

// Test using the auth utility
public class ApiTestWithAuth {

    @org.testng.annotations.Test
    public void testLoginSuccess() {
        try {
            String token = AuthUtils.login("eve.holt@reqres.in", "cityslicka");
            System.out.println("Token obtained: " + token);
        } catch (ApiAuthException e) {
            // Meaningful failure message instead of NullPointerException
            org.testng.Assert.fail("Authentication failed: " + e.getMessage()
                + " (HTTP " + e.getHttpStatusCode() + ")");
        }
    }
}

## Where Is This Used in Production?
Every framework has custom exceptions: Spring has HttpMessageNotReadableException, Hibernate has HibernateException, Selenium has NoSuchElementException. In test frameworks, custom exceptions replace cryptic NullPointerExceptions with readable failure messages that tell QA exactly what went wrong and why.

## Common Mistakes & How to Avoid Them

Mistake 1 — Catching Exception (or Throwable) and doing nothing:
// WRONG: silences all errors — bugs become invisible
try {
    riskyOperation();
} catch (Exception e) { } // swallows every exception including real bugs

// RIGHT: at minimum, log the exception
catch (Exception e) {
    System.out.println("Error in riskyOperation: " + e.getMessage());
    throw e; // re-throw if you cannot handle it here
}

Mistake 2 — Confusing throw and throws:
// throws = declaration in method signature (not handling, just warning)
public void doSomething() throws IOException { ... }

// throw = actually throwing the exception object
throw new IOException("Could not read file");

Mistake 3 — Ordering catch blocks from broad to specific (unreachable catch):
try {
    risky();
} catch (Exception e) {          // catches EVERYTHING — next catch unreachable
    System.out.println("error");
} catch (IOException e) {        // COMPILE ERROR — unreachable catch block
    System.out.println("IO");
}
// RIGHT: always order from most specific to most general

## How This Connects to Other Topics
Custom exceptions are used in API framework design to wrap REST API failures with meaningful context. The finally block connects to Selenium test teardown — closing the browser in @AfterMethod serves the same "always clean up" purpose. The try-with-resources pattern connects to resource management in file-based data-driven testing (reading CSV or Excel files).

## Quick-Reference Cheat Sheet
| Concept                  | Key Point                                          |
|--------------------------|----------------------------------------------------|
| Checked exception        | Compiler forces handling; extends Exception        |
| Unchecked exception      | Optional to handle; extends RuntimeException       |
| throw                    | Actually throws an exception RIGHT NOW             |
| throws                   | Declares a method might throw (warning to callers) |
| finally                  | ALWAYS executes — use for cleanup                  |
| Custom exception (best)  | Extend RuntimeException, add meaningful fields     |
| Catch order              | Most specific first, most general last             |
| Exception hierarchy      | Throwable > Error | Exception > RuntimeException   |
| try-with-resources       | Auto-closes AutoCloseable objects                  |


═══════════════════════════════════════════════════
TOPIC 13: Java Collections — List: ArrayList and LinkedList
═══════════════════════════════════════════════════

## What Is It?
A List is an ordered collection (sequence) that allows duplicate elements and provides positional access by index. ArrayList implements List using a dynamic array internally. LinkedList implements both List AND Deque (double-ended queue) using a doubly linked list internally. Both are in the java.util package.

## Why Does It Exist? (The Problem It Solves)
A regular Java array has a fixed size — once created, you cannot add or remove elements. ArrayList solves this with automatic resizing. LinkedList solves it differently and adds the ability to efficiently add/remove from both ends (queue/stack behavior). Generics (List<String>) were added so the compiler catches type mismatches at compile time instead of at runtime with a ClassCastException.

## Where Most People Get Confused
- ArrayList is faster for GET by index (O(1)) because the array is contiguous in memory.
- LinkedList is faster for ADD/REMOVE at the beginning or middle (O(1) for insert once you have the position, but O(n) to find the position).
- ArrayList default capacity is 10. When you add the 11th element, it creates a new array with capacity = 10 * 1.5 = 15, copies all elements over, then adds the 11th. This is called "resizing."
- Use a plain array (int[]) over ArrayList when: the size is fixed and known, performance is critical, and you are storing primitives (arrays store primitive int directly; ArrayList stores Integer objects — boxing overhead).
- Generics: List<String> means the list can only hold Strings. The compiler prevents you from adding an Integer at compile time. Without generics, you would get ClassCastException at runtime.
- Deque additional methods (from LinkedList): addFirst(), addLast(), removeFirst(), removeLast(), peekFirst(), peekLast() — for use as a queue or stack.

## Mental Model / Analogy
ArrayList = a whiteboard with numbered slots. Looking up slot #5 is instant. But inserting a word in the middle means erasing and rewriting everything after it (shifting elements).
LinkedList = a chain of sticky notes, each with an arrow to the next (and previous) one. Inserting a new note in the middle means just changing two arrows — fast. But finding note #50 means following arrows from the start — slow.

## Core Mechanics (How It Actually Works)

ArrayList basics:
import java.util.ArrayList;
import java.util.List;

List<String> names = new ArrayList<>();  // empty, default capacity 10
names.add("Alice");                       // adds to end
names.add("Bob");
names.add(0, "Zara");                     // inserts at index 0, shifts everything right

System.out.println(names.get(1));         // "Alice" — O(1) index access
names.remove("Bob");                      // removes by value
names.remove(0);                          // removes by index

System.out.println(names.size());         // 1
System.out.println(names.contains("Alice")); // true
System.out.println(names.isEmpty());      // false

// Iterating
for (String name : names) {
    System.out.println(name);
}

// ArrayList internals:
// new ArrayList<>() → internal int[] elementData with length 10
// 11th add() → new int[] with length 15 created, all elements copied
// This copying is O(n) but happens rarely — amortized O(1) per add

LinkedList as a List:
import java.util.LinkedList;
import java.util.Deque;

LinkedList<String> list = new LinkedList<>();
list.add("A");
list.add("B");
list.add("C");

// List operations work the same as ArrayList
System.out.println(list.get(1)); // "B" — but this is O(n)! traverses the chain

// Deque operations — fast because LinkedList is doubly linked
list.addFirst("Z");          // O(1) — add to front
list.addLast("D");           // O(1) — add to back (same as add())
list.removeFirst();          // O(1) — remove from front
list.removeLast();           // O(1) — remove from back
System.out.println(list.peekFirst()); // look at front without removing

// Use as a Queue (FIFO):
Deque<String> queue = new LinkedList<>();
queue.offer("task1");    // add to back
queue.offer("task2");
String next = queue.poll(); // remove from front → "task1"

// Use as a Stack (LIFO):
Deque<String> stack = new LinkedList<>();
stack.push("first");    // add to front
stack.push("second");
String top = stack.pop(); // remove from front → "second"

## Syntax / API Reference

Common List methods (same for both ArrayList and LinkedList):
list.add(element)          // add to end
list.add(index, element)   // insert at position
list.get(index)            // read by position
list.set(index, element)   // replace at position
list.remove(index)         // remove by position
list.remove(Object)        // remove by value (first occurrence)
list.size()                // number of elements
list.isEmpty()             // true if size == 0
list.contains(element)     // linear search — O(n)
list.indexOf(element)      // index of first occurrence, -1 if not found
list.clear()               // remove all elements
Collections.sort(list)     // sort in natural order

## Real-World Implementation Example
Scenario: A test framework stores test scenario names in an ArrayList and uses a LinkedList as a task queue for API requests to process in order.

import java.util.ArrayList;
import java.util.LinkedList;
import java.util.Deque;
import java.util.List;

public class TestRunManager {

    public static void main(String[] args) {

        // ArrayList — ordered list of test scenarios, access by index
        List<String> testScenarios = new ArrayList<>();
        testScenarios.add("Login with valid credentials");
        testScenarios.add("Login with invalid password");
        testScenarios.add("View user profile");
        testScenarios.add("Update user profile");

        // Access test by index (O(1) — fast)
        System.out.println("First test: " + testScenarios.get(0));

        // Iterate all tests
        for (int i = 0; i < testScenarios.size(); i++) {
            System.out.println("Running test " + (i+1) + ": " + testScenarios.get(i));
        }

        // LinkedList as a queue for processing API requests in order (FIFO)
        Deque<String> apiRequestQueue = new LinkedList<>();
        apiRequestQueue.offer("POST /api/login");          // add to back
        apiRequestQueue.offer("GET /api/users/1");
        apiRequestQueue.offer("PUT /api/users/1");
        apiRequestQueue.offer("DELETE /api/users/1");

        System.out.println("\nProcessing API requests in order:");
        while (!apiRequestQueue.isEmpty()) {
            String request = apiRequestQueue.poll();   // remove from front (FIFO)
            System.out.println("Executing: " + request);
        }
    }
}

// Output:
// First test: Login with valid credentials
// Running test 1: Login with valid credentials
// ...
// Processing API requests in order:
// Executing: POST /api/login
// Executing: GET /api/users/1
// ...

## Where Is This Used in Production?
ArrayList is the most used Java collection. Every REST Assured method that returns multiple items (response.jsonPath().getList("data")) returns an ArrayList. TestNG internally uses List<ITestResult> to collect test results. WebDriver's findElements() returns List<WebElement> — an ArrayList under the hood.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using LinkedList.get(index) in a loop (catastrophic performance):
// WRONG: Each get(i) traverses from the head — O(n) per call → O(n²) total
LinkedList<String> list = new LinkedList<>(someData);
for (int i = 0; i < list.size(); i++) {
    System.out.println(list.get(i)); // traverses chain every time!
}

// RIGHT: Use enhanced for-loop (uses iterator internally — O(1) per step)
for (String s : list) {
    System.out.println(s);
}

Mistake 2 — Assuming remove(int) and remove(Object) behave the same:
List<Integer> nums = new ArrayList<>(java.util.Arrays.asList(1, 2, 3));
nums.remove(1);                     // removes by INDEX 1 → removes "2", list is [1, 3]
nums.remove(Integer.valueOf(1));    // removes by VALUE 1 → removes "1", list is [2, 3]

Mistake 3 — Storing raw types without generics:
// WRONG: No generics — ClassCastException at runtime
List data = new ArrayList();
data.add("test");
data.add(42);
String s = (String) data.get(1); // ClassCastException at runtime!

// RIGHT: Use generics — compiler catches the type mismatch
List<String> data = new ArrayList<>();
data.add("test");
// data.add(42); // COMPILE ERROR — caught early

## How This Connects to Other Topics
The Deque interface on LinkedList connects to the Queue and Stack data structures used in interview coding problems. Understanding ArrayList resizing (copy on growth) connects to performance-sensitive discussions. The concept of Generics (why type-safe collections) connects directly to the Functional Interfaces topic where you use typed Predicate<T>, Function<T, R>, etc.

## Quick-Reference Cheat Sheet
| Feature          | ArrayList                | LinkedList (as List)       |
|------------------|--------------------------|----------------------------|
| Internal structure | Dynamic array          | Doubly linked list         |
| Default capacity | 10                       | N/A (grows node by node)   |
| get(index)       | O(1) — fast              | O(n) — slow                |
| add(end)         | O(1) amortized           | O(1) — fast                |
| add(middle)      | O(n) — shifts elements   | O(1) insert + O(n) find    |
| remove(middle)   | O(n) — shifts elements   | O(1) remove + O(n) find    |
| Extra interfaces | List                     | List + Deque               |
| Use case         | General purpose list     | Queue, Stack, frequent add/remove at ends |


═══════════════════════════════════════════════════
TOPIC 14: Java Collections — Set: HashSet, LinkedHashSet, TreeSet
═══════════════════════════════════════════════════

## What Is It?
A Set is a collection that does NOT allow duplicate elements. Adding an element that already exists is silently ignored (no exception). The three main implementations differ in ordering: HashSet has no defined order, LinkedHashSet preserves insertion order, and TreeSet maintains elements in sorted (natural) order.

## Why Does It Exist? (The Problem It Solves)
When you need a collection where every element must be unique (user IDs, email addresses, test case names run so far), a Set is the right tool. You could use a List with a contains() check before every add, but that is O(n) per add. HashSet adds and checks membership in O(1) using hashing — dramatically faster for large datasets.

## Where Most People Get Confused
- HashSet does NOT guarantee any order. Iterating a HashSet gives elements in an unpredictable sequence.
- LinkedHashSet preserves INSERTION order — the order in which you added elements. It does this by maintaining a doubly linked list alongside the hash table. This is the "before/after node logic" — each entry has pointers to the previous and next inserted entry.
- TreeSet is always sorted in natural order by default (or by a custom Comparator). For Strings, natural order is alphabetical. For Integers, it is ascending numeric.
- For TreeSet with custom objects: the objects MUST implement Comparable (natural ordering via compareTo()) OR you must provide a Comparator to the TreeSet constructor. Without either, you get ClassCastException at runtime when the SECOND element is added (not the first — the first insert succeeds but comparison happens when inserting the second).
- HashSet uses a HashMap internally. LinkedHashSet uses a LinkedHashMap internally.

## Mental Model / Analogy
HashSet = a bag of marbles. You can put marbles in and take them out, and no two marbles will be identical. But you cannot predict what order you will grab them.
LinkedHashSet = a numbered ticket system at a deli. Each person (element) gets a number (doubly linked list position) when they arrive. You serve them in arrival order, and no one gets a duplicate ticket.
TreeSet = a dictionary. Words (elements) are always in alphabetical (sorted) order, no duplicates.

## Core Mechanics (How It Actually Works)

HashSet:
import java.util.HashSet;
import java.util.Set;

Set<String> fruits = new HashSet<>();
fruits.add("Mango");
fruits.add("Apple");
fruits.add("Banana");
fruits.add("Mango");  // duplicate — silently ignored, no error

System.out.println(fruits.size());     // 3 (not 4)
System.out.println(fruits.contains("Apple")); // true — O(1)

// Order NOT guaranteed:
for (String f : fruits) {
    System.out.println(f); // might print: Banana, Mango, Apple — any order
}

LinkedHashSet (insertion order preserved):
import java.util.LinkedHashSet;

Set<String> fruits = new LinkedHashSet<>();
fruits.add("Mango");
fruits.add("Apple");
fruits.add("Banana");
fruits.add("Mango"); // duplicate ignored

for (String f : fruits) {
    System.out.println(f); // ALWAYS: Mango, Apple, Banana (insertion order)
}
// How? LinkedHashSet = HashSet + doubly linked list
// Each entry stores a reference to the next and previous inserted entry
// So the order is remembered regardless of the hash

TreeSet (sorted order):
import java.util.TreeSet;

Set<Integer> numbers = new TreeSet<>();
numbers.add(5);
numbers.add(1);
numbers.add(3);
numbers.add(1); // duplicate ignored

for (int n : numbers) {
    System.out.println(n); // ALWAYS: 1, 3, 5 (ascending natural order)
}

TreeSet with custom objects (Comparable required):
public class Employee implements Comparable<Employee> {
    String name;
    int id;

    public Employee(String name, int id) { this.name = name; this.id = id; }

    @Override
    public int compareTo(Employee other) {
        return Integer.compare(this.id, other.id); // sort by employee ID
    }

    @Override
    public String toString() { return name + "(" + id + ")"; }
}

Set<Employee> employees = new TreeSet<>();
employees.add(new Employee("Charlie", 3));
employees.add(new Employee("Alice", 1));
employees.add(new Employee("Bob", 2));

for (Employee e : employees) {
    System.out.println(e); // Alice(1), Bob(2), Charlie(3) — sorted by ID
}

TreeSet with Comparator (when you cannot modify the class):
Set<String> reversed = new TreeSet<>((a, b) -> b.compareTo(a)); // reverse alphabetical
reversed.add("Banana");
reversed.add("Apple");
reversed.add("Mango");
for (String s : reversed) System.out.println(s); // Mango, Banana, Apple

## Syntax / API Reference

Common Set methods (same across HashSet, LinkedHashSet, TreeSet):
set.add(element)        // add element, returns false if already present
set.remove(element)     // remove element
set.contains(element)   // membership check
set.size()              // count of elements
set.isEmpty()           // true if empty
set.clear()             // remove all elements
set.iterator()          // get an iterator

TreeSet-only methods:
treeSet.first()         // smallest element
treeSet.last()          // largest element
treeSet.headSet(element)    // all elements less than element
treeSet.tailSet(element)    // all elements >= element
treeSet.subSet(from, to)    // elements from (inclusive) to to (exclusive)

## Real-World Implementation Example
Scenario: A test automation framework uses a Set to track which test IDs have already been executed (deduplication), and a TreeSet to produce a sorted report of passed test names.

import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.TreeSet;

public class TestTracker {

    // HashSet — fast membership check for "already executed" tracking
    private Set<String> executedTestIds = new HashSet<>();

    public boolean shouldExecute(String testId) {
        // returns true if testId was NOT in the set (i.e., it was added fresh)
        return executedTestIds.add(testId); // add() returns false for duplicates
    }

    public static void main(String[] args) {
        TestTracker tracker = new TestTracker();

        // Simulate test execution — some test IDs appear twice (duplicates)
        String[] incomingTests = {"TC001", "TC002", "TC001", "TC003", "TC002"};
        for (String id : incomingTests) {
            if (tracker.shouldExecute(id)) {
                System.out.println("Running test: " + id);
            } else {
                System.out.println("Skipping duplicate: " + id);
            }
        }

        // TreeSet — sorted report of passed tests
        Set<String> passedTests = new TreeSet<>();
        passedTests.add("Login_ValidCredentials");
        passedTests.add("API_CreateUser");
        passedTests.add("API_DeleteUser");
        passedTests.add("Login_InvalidPassword");

        System.out.println("\nPassed Tests (sorted):");
        for (String test : passedTests) {
            System.out.println("  PASS: " + test); // alphabetical order
        }
    }
}

// Output:
// Running test: TC001
// Running test: TC002
// Skipping duplicate: TC001
// Running test: TC003
// Skipping duplicate: TC002
//
// Passed Tests (sorted):
//   PASS: API_CreateUser
//   PASS: API_DeleteUser
//   PASS: Login_InvalidPassword
//   PASS: Login_ValidCredentials

## Where Is This Used in Production?
Sets are used whenever uniqueness is the business rule: unique user emails, unique product SKUs, unique test IDs in a suite. LinkedHashSet is used when the order of addition matters — for example, maintaining the sequence of steps in a test scenario while ensuring no step is duplicated. TreeSet powers sorted displays in admin dashboards and sorted reports.

## Common Mistakes & How to Avoid Them

Mistake 1 — Expecting a specific order from HashSet:
// WRONG: Assumes HashSet will print in insertion order
Set<String> set = new HashSet<>();
set.add("A"); set.add("B"); set.add("C");
System.out.println(set); // might print [B, C, A] — undefined!

// RIGHT: If order matters, use LinkedHashSet or TreeSet

Mistake 2 — Adding custom objects to TreeSet without Comparable:
Set<Employee> emp = new TreeSet<>();
emp.add(new Employee("Alice")); // OK — first element
emp.add(new Employee("Bob"));   // ClassCastException! Employee cannot be compared

// RIGHT: implement Comparable<Employee> in Employee OR pass a Comparator to TreeSet

Mistake 3 — Assuming add() throws exception for duplicates:
// add() returns false for duplicates but throws NO exception
boolean added = set.add("duplicate"); // added = false, no exception
// This is correct behavior — no need to check before adding

## How This Connects to Other Topics
HashSet uses HashMap internally — understanding HashMap (next topic) explains why HashSet requires hashCode() and equals() to be properly implemented for custom objects. The Comparable vs Comparator choice for TreeSet is the same choice used in TreeMap and sorting collections in general.

## Quick-Reference Cheat Sheet
| Feature          | HashSet         | LinkedHashSet          | TreeSet                    |
|------------------|-----------------|------------------------|----------------------------|
| Duplicates       | No              | No                     | No                         |
| Null element     | One null allowed| One null allowed        | No null (NullPointerException) |
| Order            | None (random)   | Insertion order        | Sorted (natural/comparator)|
| Performance add/contains | O(1)  | O(1)                   | O(log n)                   |
| Internal structure | HashMap       | LinkedHashMap          | Red-Black Tree             |
| Requires Comparable? | No         | No                     | Yes (for custom objects)   |
| Use case         | Fast uniqueness | Uniqueness + order     | Uniqueness + sorted display|
