
═══════════════════════════════════════════════════
TOPIC 15: Java Collections — Map: HashMap, LinkedHashMap, TreeMap, ConcurrentHashMap
═══════════════════════════════════════════════════

## What Is It?
A Map stores key-value pairs. Each key is unique — you cannot have two entries with the same key. HashMap gives you the fastest performance with no ordering. LinkedHashMap preserves insertion order. TreeMap keeps keys in sorted order. ConcurrentHashMap is thread-safe for multi-threaded environments (like parallel test execution).

## Why Does It Exist? (The Problem It Solves)
When you need to look up a value BY a key — "what is the email address for user ID 42?" — a List requires scanning all elements one by one. A HashMap finds it in O(1) using hashing. Maps model all real-world key-value relationships: configuration files, API response caches, test data storage, word frequency counts.

## Where Most People Get Confused
- Duplicate KEYS: if you put() the same key twice, the second value REPLACES the first. No exception is thrown.
- Duplicate VALUES: allowed. Multiple keys can map to the same value.
- HashMap does NOT guarantee any key order. If you iterate a HashMap, keys come out in unpredictable sequence.
- null keys: HashMap allows ONE null key and multiple null values. TreeMap does NOT allow null keys (NullPointerException).
- Mutable objects as keys is dangerous. If you use a custom object as a key and then mutate it AFTER inserting, its hashCode changes and the entry becomes unreachable. Always use immutable objects (String, Integer) as keys.
- TreeMap internal structure is a Red-Black Tree (self-balancing binary search tree) — this is why it is always sorted and why add/get is O(log n) instead of O(1).
- ConcurrentHashMap vs Hashtable: both are thread-safe, but ConcurrentHashMap is segmented (allows concurrent reads and limited concurrent writes), making it far faster than Hashtable which synchronizes the entire map on every operation.

## Mental Model / Analogy
HashMap = a library with an index card catalog. You look up a book by title (key) and the card tells you the shelf location (value). Fast lookup, no particular order on the cards.
LinkedHashMap = same library but the cards are kept in the order they were filed. The most recently registered book is last in the filing system.
TreeMap = same library but the cards are filed alphabetically by title. Finding card "T" takes you directly to the T section.
ConcurrentHashMap = the same library with multiple librarians (threads) who can look up cards simultaneously in different sections without blocking each other.

## Core Mechanics (How It Actually Works)

HashMap basics:
import java.util.HashMap;
import java.util.Map;

Map<String, Integer> scores = new HashMap<>();
scores.put("Alice", 95);
scores.put("Bob", 87);
scores.put("Charlie", 92);
scores.put("Alice", 100); // duplicate key — REPLACES 95 with 100, no exception

System.out.println(scores.get("Alice"));          // 100
System.out.println(scores.getOrDefault("Dave", 0)); // Dave not found → returns 0 (default)
System.out.println(scores.containsKey("Bob"));    // true
System.out.println(scores.containsValue(87));     // true
System.out.println(scores.size());                // 3

scores.putIfAbsent("Bob", 50); // Bob already exists — does NOT replace 87
System.out.println(scores.get("Bob")); // still 87

// Iterating all entries
for (Map.Entry<String, Integer> entry : scores.entrySet()) {
    System.out.println(entry.getKey() + " → " + entry.getValue());
}

LinkedHashMap (insertion order preserved):
import java.util.LinkedHashMap;

Map<String, String> config = new LinkedHashMap<>();
config.put("baseUrl", "https://reqres.in");
config.put("timeout", "30");
config.put("env", "QA");

for (Map.Entry<String, String> e : config.entrySet()) {
    System.out.println(e.getKey() + "=" + e.getValue());
}
// Outputs in insertion order: baseUrl, timeout, env (always)

TreeMap (sorted by key):
import java.util.TreeMap;

Map<String, Integer> wordCount = new TreeMap<>();
wordCount.put("banana", 3);
wordCount.put("apple", 5);
wordCount.put("cherry", 1);

for (Map.Entry<String, Integer> e : wordCount.entrySet()) {
    System.out.println(e.getKey() + ": " + e.getValue());
}
// Output: apple: 5, banana: 3, cherry: 1 (alphabetical)

// Custom sort — reverse alphabetical
Map<String, Integer> reversed = new TreeMap<>((a, b) -> b.compareTo(a));
// cherry, banana, apple — reverse order

ConcurrentHashMap (thread-safe parallel test execution):
import java.util.concurrent.ConcurrentHashMap;

// Safe to use from multiple threads simultaneously
ConcurrentHashMap<String, String> testResults = new ConcurrentHashMap<>();
// Multiple test threads can write results concurrently without corruption
testResults.put("TC001", "PASS");
testResults.put("TC002", "FAIL");

// getOrDefault is also thread-safe
String result = testResults.getOrDefault("TC003", "NOT_RUN");

## Syntax / API Reference

map.put(key, value)           // add or replace entry
map.get(key)                  // returns value, or null if key not found
map.getOrDefault(key, defVal) // returns value, or defVal if key not found
map.containsKey(key)          // true if key exists
map.containsValue(val)        // true if any value equals val
map.remove(key)               // remove entry
map.size()                    // number of entries
map.isEmpty()                 // true if no entries
map.keySet()                  // Set of all keys
map.values()                  // Collection of all values
map.entrySet()                // Set<Map.Entry<K,V>> of all key-value pairs
map.putIfAbsent(key, value)   // only puts if key is NOT already present
map.forEach((k, v) -> ...)    // Java 8 iteration

## Real-World Implementation Example
Scenario: A QA stores test run results in a ConcurrentHashMap (parallel execution), then uses a LinkedHashMap to produce an ordered summary report.

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

public class TestResultStorage {

    // Thread-safe storage for parallel test execution
    private static ConcurrentHashMap<String, String> results = new ConcurrentHashMap<>();

    // Simulates a test running on a thread
    public static void recordResult(String testName, String status) {
        results.put(testName, status);
    }

    public static void printReport() {
        // Copy into LinkedHashMap to display in consistent, alphabetical order
        // (ConcurrentHashMap has no guaranteed order)
        Map<String, String> orderedResults = new java.util.TreeMap<>(results);

        int passed = 0, failed = 0;

        for (Map.Entry<String, String> entry : orderedResults.entrySet()) {
            System.out.println("[" + entry.getValue() + "] " + entry.getKey());
            if ("PASS".equals(entry.getValue())) passed++;
            else failed++;
        }

        System.out.println("Total: " + results.size() + " | Pass: " + passed + " | Fail: " + failed);
    }

    public static void main(String[] args) throws InterruptedException {
        // Simulate parallel test execution from multiple threads
        Thread t1 = new Thread(() -> recordResult("Login_ValidCredentials", "PASS"));
        Thread t2 = new Thread(() -> recordResult("Login_InvalidPassword", "PASS"));
        Thread t3 = new Thread(() -> recordResult("API_CreateUser", "FAIL"));
        Thread t4 = new Thread(() -> recordResult("API_DeleteUser", "PASS"));

        t1.start(); t2.start(); t3.start(); t4.start();
        t1.join(); t2.join(); t3.join(); t4.join();

        printReport();
    }
}

// Map.getOrDefault example — counting API call frequencies
Map<String, Integer> apiCallCount = new HashMap<>();
String[] calls = {"GET /users", "POST /users", "GET /users", "DELETE /users", "GET /users"};

for (String call : calls) {
    // If key exists: increment by 1. If not: start at 0, then add 1.
    apiCallCount.put(call, apiCallCount.getOrDefault(call, 0) + 1);
}
// Result: {GET /users=3, POST /users=1, DELETE /users=1}

## Where Is This Used in Production?
HashMap is the most commonly used Java collection overall. Spring Boot uses Map<String, Object> to hold JSON request bodies. Test frameworks use Map<String, String> to store test data loaded from Excel/CSV files. The coding interview "first non-repeating character" problem (in this document) uses HashMap for frequency counting. ConcurrentHashMap is the standard for any shared state in multi-threaded test execution.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using HashMap when thread safety is needed:
// WRONG: In parallel test execution, two threads writing to HashMap simultaneously
// can corrupt internal state (infinite loop, data loss)
Map<String, String> results = new HashMap<>(); // NOT thread-safe

// RIGHT:
Map<String, String> results = new ConcurrentHashMap<>(); // thread-safe

Mistake 2 — Iterating and modifying a HashMap simultaneously:
// WRONG: ConcurrentModificationException
for (String key : map.keySet()) {
    if (someCondition) map.remove(key); // modifying while iterating!
}

// RIGHT: Use Iterator with remove(), or collect keys first
map.entrySet().removeIf(entry -> someCondition(entry.getKey()));

Mistake 3 — Putting a mutable object as a key:
List<String> key = new ArrayList<>(Arrays.asList("a", "b"));
map.put(key, "value");
key.add("c"); // mutates the key — its hashCode changed!
map.get(key); // returns null — the key is "lost" internally

// RIGHT: Always use immutable objects (String, Integer, enums) as Map keys

## How This Connects to Other Topics
HashMap is what HashSet uses internally (a HashSet<String> is essentially a HashMap<String, Object> where values are ignored). The Comparator used for TreeMap custom sorting is the same Comparator used in TreeSet. ConcurrentHashMap connects to the parallel execution discussion in the TestNG topics.

## Quick-Reference Cheat Sheet
| Feature          | HashMap       | LinkedHashMap    | TreeMap          | ConcurrentHashMap |
|------------------|---------------|------------------|------------------|-------------------|
| Key order        | None          | Insertion order  | Sorted (natural) | None              |
| Null keys        | 1 allowed     | 1 allowed        | NOT allowed      | NOT allowed       |
| Thread-safe?     | No            | No               | No               | Yes               |
| get/put perf     | O(1)          | O(1)             | O(log n)         | O(1)              |
| Internal struct  | Hash table    | Hash + linked list | Red-Black Tree | Segmented hash    |
| Use case         | General fast  | Order-sensitive  | Sorted keys      | Parallel execution|


═══════════════════════════════════════════════════
TOPIC 16: Java Collections — Iterators, fail-fast and ConcurrentModificationException
═══════════════════════════════════════════════════

## What Is It?
An Iterator is an object that traverses a collection one element at a time. ListIterator is an extended version for Lists that supports bidirectional traversal and modification while iterating. "fail-fast" is a safety mechanism — if a collection is structurally modified (elements added or removed) while iterating over it, it immediately throws ConcurrentModificationException rather than silently producing wrong results.

## Why Does It Exist? (The Problem It Solves)
Without a standard iterator, every collection would need its own looping mechanism. Iterator provides a uniform way to traverse any collection. The fail-fast mechanism exists to protect you from a subtle bug: if you remove elements from a List while iterating with a regular for-each loop, the index shifts unpredictably and elements can be silently skipped. ConcurrentModificationException makes this problem loud and obvious instead of silent.

## Where Most People Get Confused
- fail-fast is about STRUCTURAL modification (add or remove elements) during iteration. Simply changing an element's value is NOT structural and does NOT trigger the exception.
- The only safe way to remove elements during iteration is through iterator.remove() — not collection.remove().
- ListIterator is only for Lists — it does NOT work with Sets or Maps.
- Iterator can only go forward. ListIterator can go forward (next()) and backward (previous()).
- ConcurrentModificationException can also happen when two threads share a collection — one iterating, one modifying. The solution is ConcurrentHashMap, CopyOnWriteArrayList, or proper synchronization.

## Mental Model / Analogy
Iterator = a bookmark in a book. It remembers where you are, and you call next() to flip to the next page. fail-fast = the book has a seal on its spine. If someone tears out or inserts pages while you are reading (structural modification), the seal breaks and you immediately know the book is invalid — you cannot trust what you are reading.

## Core Mechanics (How It Actually Works)

Basic Iterator usage:
import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

List<String> names = new ArrayList<>();
names.add("Alice");
names.add("Bob");
names.add("Charlie");

Iterator<String> it = names.iterator();
while (it.hasNext()) {            // hasNext() returns false when no more elements
    String name = it.next();      // moves cursor forward and returns current element
    System.out.println(name);
}

Safe removal during iteration (using iterator.remove()):
Iterator<String> it = names.iterator();
while (it.hasNext()) {
    String name = it.next();
    if (name.startsWith("B")) {
        it.remove();  // SAFE — removes last element returned by next()
    }
}
System.out.println(names); // [Alice, Charlie]

ConcurrentModificationException — the wrong way:
Iterator<String> it = names.iterator();
while (it.hasNext()) {
    String name = it.next();
    if (name.startsWith("B")) {
        names.remove(name); // WRONG — modifying list directly while iterating
        // throws ConcurrentModificationException
    }
}

// Also wrong with for-each loop:
for (String name : names) {
    if (name.startsWith("B")) {
        names.remove(name); // ConcurrentModificationException
    }
}

// Modern Java alternative — removeIf (Java 8):
names.removeIf(name -> name.startsWith("B")); // safe, no exception

ListIterator — bidirectional traversal with modification:
import java.util.ListIterator;

List<String> items = new ArrayList<>(java.util.Arrays.asList("A", "B", "C"));
ListIterator<String> lit = items.listIterator();

// Forward traversal
while (lit.hasNext()) {
    String item = lit.next();
    if (item.equals("B")) {
        lit.set("B_MODIFIED");  // replace the current element
        lit.add("B_EXTRA");     // add an element AFTER the current position
    }
}
System.out.println(items); // [A, B_MODIFIED, B_EXTRA, C]

// Backward traversal
while (lit.hasPrevious()) {
    System.out.println(lit.previous()); // C, B_EXTRA, B_MODIFIED, A
}

## Syntax / API Reference

Iterator methods:
it.hasNext()    // returns true if there are more elements
it.next()       // moves cursor forward, returns current element
it.remove()     // removes the element returned by the last next() call

ListIterator additional methods:
lit.hasPrevious()   // true if there are elements before current position
lit.previous()      // moves cursor backward, returns element
lit.nextIndex()     // index of element that next() would return
lit.previousIndex() // index of element that previous() would return
lit.set(element)    // replaces last element returned by next() or previous()
lit.add(element)    // inserts element before the element that next() would return

## Real-World Implementation Example
Scenario: A test framework cleans up its list of active test scenarios — removing any that have a "SKIP" status during the pre-execution phase — using a safe iterator-based removal.

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

public class TestSuitePreprocessor {

    static class TestScenario {
        String name;
        String status; // "RUN", "SKIP", "PENDING"

        TestScenario(String name, String status) {
            this.name = name;
            this.status = status;
        }
    }

    public static void main(String[] args) {
        List<TestScenario> scenarios = new ArrayList<>();
        scenarios.add(new TestScenario("Login Test", "RUN"));
        scenarios.add(new TestScenario("Payment Test", "SKIP"));   // to be removed
        scenarios.add(new TestScenario("Logout Test", "RUN"));
        scenarios.add(new TestScenario("Profile Test", "SKIP"));   // to be removed
        scenarios.add(new TestScenario("Search Test", "PENDING"));

        System.out.println("Before cleanup: " + scenarios.size() + " scenarios");

        // Safe removal using Iterator — no ConcurrentModificationException
        Iterator<TestScenario> it = scenarios.iterator();
        while (it.hasNext()) {
            TestScenario scenario = it.next();
            if ("SKIP".equals(scenario.status)) {
                it.remove(); // safe removal via iterator
                System.out.println("Removed: " + scenario.name);
            }
        }

        System.out.println("After cleanup: " + scenarios.size() + " scenarios");
        for (TestScenario s : scenarios) {
            System.out.println("  " + s.name + " [" + s.status + "]");
        }
    }
}

// Output:
// Before cleanup: 5 scenarios
// Removed: Payment Test
// Removed: Profile Test
// After cleanup: 3 scenarios
//   Login Test [RUN]
//   Logout Test [RUN]
//   Search Test [PENDING]

## Where Is This Used in Production?
Iterators are used internally by the Java enhanced for-each loop — every for (String s : list) compiles to Iterator usage. Spring's BeanFactory uses iterators to process registered beans. TestNG's test runner iterates over the list of test methods using an iterator.

## Common Mistakes & How to Avoid Them

Mistake 1 — Calling next() without checking hasNext():
Iterator<String> it = list.iterator();
String s = it.next(); // NoSuchElementException if list is empty!

// RIGHT: Always guard with hasNext()
if (it.hasNext()) { String s = it.next(); }
// OR use the while(it.hasNext()) pattern

Mistake 2 — Using collection.remove() instead of iterator.remove():
// WRONG: throws ConcurrentModificationException
while (it.hasNext()) { if (condition) list.remove(it.next()); }

// RIGHT:
while (it.hasNext()) { if (condition) it.remove(); }

// OR (Java 8+, cleanest):
list.removeIf(element -> condition);

## How This Connects to Other Topics
Iterator is the mechanism behind the enhanced for-each loop — understanding this explains why for-each over a HashMap iterates the entry set in unpredictable order. The ConcurrentModificationException connects to the thread-safety discussion in ConcurrentHashMap. The removeIf() pattern connects to the Stream API and Lambda expressions topic.

## Quick-Reference Cheat Sheet
| Feature                | Iterator               | ListIterator                   |
|------------------------|------------------------|--------------------------------|
| Works with             | Any Collection         | List only                      |
| Direction              | Forward only           | Forward and backward           |
| hasNext() / hasPrevious() | hasNext()           | Both                           |
| Can add during iteration | No                   | Yes (lit.add())                |
| Can replace during iteration | No              | Yes (lit.set())                |
| Safe remove during iteration | Yes (it.remove()) | Yes (lit.remove())           |
| fail-fast              | Yes                    | Yes                            |
| ConcurrentModificationException | On structural modification | On structural modification |


═══════════════════════════════════════════════════
TOPIC 17: String, StringBuffer, and StringBuilder
═══════════════════════════════════════════════════

## What Is It?
String is Java's immutable text type — once created, a String object's value can never change. Any "modification" creates a NEW String object. StringBuffer is a mutable text container that is thread-safe (synchronized). StringBuilder is a mutable text container that is NOT thread-safe but is faster. String interning is the Java mechanism that caches frequently used String literals in a "String pool."

## Why Does It Exist? (The Problem It Solves)
String's immutability makes it safe to share across threads and use as HashMap keys. But when you concatenate thousands of strings in a loop, creating a new object every time is extremely wasteful. StringBuilder solves this by appending to the same memory buffer, making string building O(1) per append. StringBuffer provides the same capability when multiple threads need to build a string concurrently.

## Where Most People Get Confused
- String with == vs .equals(): == compares REFERENCES (are they the same object in memory?). .equals() compares the CHARACTER CONTENT.
- The String pool: String literals ("hello") are stored in the pool and REUSED. Two references to "hello" point to the SAME object. But new String("hello") forces creation of a NEW object outside the pool.
- Concatenation in a loop: "result += word" inside a loop creates a new String on every iteration — O(n²) total. Use StringBuilder for loop-based string building.
- StringBuffer vs StringBuilder: StringBuffer adds the synchronized keyword to every method — safe for multiple threads but slower. StringBuilder has no synchronization — faster but single-threaded only. In test code (usually single-threaded string building), always choose StringBuilder.
- String is final: nobody can subclass String, which is why you can trust that a String you receive will always be a String with reliable behavior.

## Mental Model / Analogy
String = a marble slab with text carved into it. If you want to "change" it, you must carve a brand new slab. Expensive for repeated changes, but the original is guaranteed to never change.
StringBuilder = a whiteboard. You can erase and write freely. Fast for repeated changes, but only one person should use it at a time.
StringBuffer = a whiteboard with a lock. Multiple people can use it safely because only one person holds the marker at a time, but acquiring the lock takes extra time.

## Core Mechanics (How It Actually Works)

String immutability and the pool:
String a = "hello";          // stored in String pool
String b = "hello";          // reuses the same pool object
String c = new String("hello"); // forces a new heap object, NOT in pool

System.out.println(a == b);  // true  — same pool object
System.out.println(a == c);  // false — c is a different heap object
System.out.println(a.equals(c)); // true  — same content
System.out.println(a.equals(b)); // true  — same content

// INTERVIEW OUTPUT PREDICTION — this is frequently asked!
String x = "java";
String y = "java";
String z = new String("java");
System.out.println(x == y);     // true  (both from pool)
System.out.println(x == z);     // false (z is new heap object)
System.out.println(x.equals(z)); // true  (same characters)

String concatenation inefficiency in loops:
String result = "";
for (int i = 0; i < 1000; i++) {
    result += "word"; // creates 1000 new String objects! O(n²)
}
// Each += creates a new String, copies all characters, then discards the old one

StringBuilder (efficient string building):
StringBuilder sb = new StringBuilder();
for (int i = 0; i < 1000; i++) {
    sb.append("word"); // modifies the same buffer — O(1) per append
}
String result = sb.toString(); // only ONE String object created at the end

// Common StringBuilder methods:
sb.append("text");          // add to end
sb.insert(5, "text");       // insert at position
sb.delete(2, 5);            // delete from index 2 to 5 (exclusive)
sb.reverse();               // reverse the content
sb.replace(2, 5, "new");    // replace characters from 2 to 5
sb.length();                // current length
sb.charAt(3);               // character at position
sb.toString();              // convert to immutable String

StringBuffer (thread-safe version of StringBuilder):
StringBuffer sbuf = new StringBuffer();
sbuf.append("thread-safe append");
// Same API as StringBuilder, but synchronized — slower in single-threaded code

## Real-World Implementation Example
Scenario: A QA utility builds an API request body dynamically from a list of fields, and demonstrates the String pool behavior that often appears in Java output prediction interview questions.

public class StringDemo {

    // Efficient query builder using StringBuilder
    public static String buildJsonBody(String name, String email, String role) {
        StringBuilder json = new StringBuilder();
        json.append("{");
        json.append("\"name\": \"").append(name).append("\", ");
        json.append("\"email\": \"").append(email).append("\", ");
        json.append("\"role\": \"").append(role).append("\"");
        json.append("}");
        return json.toString();
        // Output: {"name": "Anurag", "email": "a@test.com", "role": "QA"}
    }

    // Common interview output prediction scenarios
    public static void stringPoolDemo() {
        String s1 = "QA";
        String s2 = "QA";
        String s3 = new String("QA");
        String s4 = s3.intern(); // forces s3 into pool, returns pool reference

        System.out.println(s1 == s2);       // true  — both point to pool
        System.out.println(s1 == s3);       // false — s3 is heap, not pool
        System.out.println(s1.equals(s3));  // true  — same content
        System.out.println(s1 == s4);       // true  — intern() returned pool object
    }

    // Demonstrating why StringBuilder beats concatenation
    public static void performanceDemo() {
        // String concatenation — 10000 iterations, 10000 intermediate String objects
        long start = System.currentTimeMillis();
        String result1 = "";
        for (int i = 0; i < 10000; i++) result1 += "x";
        System.out.println("String concat: " + (System.currentTimeMillis() - start) + "ms");

        // StringBuilder — 1 buffer modified in place, 1 final String
        start = System.currentTimeMillis();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < 10000; i++) sb.append("x");
        String result2 = sb.toString();
        System.out.println("StringBuilder: " + (System.currentTimeMillis() - start) + "ms");
        // StringBuilder is dramatically faster — often 100x+ for large iterations
    }

    public static void main(String[] args) {
        System.out.println(buildJsonBody("Anurag", "a@test.com", "QA"));
        stringPoolDemo();
        performanceDemo();
    }
}

## Where Is This Used in Production?
StringBuilder is used in every logging framework (SLF4J builds log messages using it internally), every template engine, and every code that constructs SQL queries or JSON bodies dynamically. The String pool is used by the JVM to deduplicate string constants — class names, method names, field names, and all string literals in your code live in the pool. String.equals() vs == is one of the most common Java bugs found in code reviews.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using == to compare Strings:
// WRONG: This sometimes works (pool objects) but is unreliable
if (username == "admin") { ... } // may return false even if content matches

// RIGHT: Always use .equals() for content comparison
if ("admin".equals(username)) { ... } // null-safe version (no NPE if username is null)

Mistake 2 — String concatenation inside a loop:
// WRONG: Creates thousands of intermediate String objects
String csv = "";
for (String value : values) {
    csv += value + ","; // new String every iteration
}

// RIGHT: Use StringBuilder
StringBuilder sb = new StringBuilder();
for (String value : values) {
    sb.append(value).append(",");
}
String csv = sb.toString();

Mistake 3 — Choosing StringBuffer in single-threaded code:
// WRONG: Unnecessary synchronization overhead
StringBuffer sb = new StringBuffer(); // slower, no benefit in single thread

// RIGHT: StringBuilder for single-threaded string building
StringBuilder sb = new StringBuilder(); // faster

## How This Connects to Other Topics
String is the most common HashMap key — understanding String's equals() and hashCode() contract matters for how HashMap finds entries. The String pool concept connects to the Java memory model. StringBuilder is frequently used in the Stream API when collecting and joining strings (Collectors.joining() does this internally).

## Quick-Reference Cheat Sheet
| Feature             | String            | StringBuilder     | StringBuffer       |
|---------------------|-------------------|-------------------|--------------------|
| Mutable?            | No (immutable)    | Yes               | Yes                |
| Thread-safe?        | Yes (immutable)   | No                | Yes (synchronized) |
| Performance         | Slow for building | Fast              | Slower than SB     |
| Use case            | Store text values | Build strings     | Concurrent building|
| Compare content     | .equals()         | .equals()         | .equals()          |
| Compare reference   | == (avoid!)       | ==                | ==                 |
| String pool         | Yes (literals)    | N/A               | N/A                |
| new String("abc")   | Forces heap alloc | N/A               | N/A                |
