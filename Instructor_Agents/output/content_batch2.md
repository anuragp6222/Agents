
═══════════════════════════════════════════════════
TOPIC 6: RequestSpecification & ResponseSpecification
═══════════════════════════════════════════════════

## What Is It?
A RequestSpecification is a reusable object that bundles your standard request configuration — base URL, headers, authentication, content type — into one place so you do not repeat it in every test. A ResponseSpecification is the same idea for the response side — bundle your common assertions (e.g., always check Content-Type, always check status is not 5xx) into one object and apply it to multiple tests.

## Why Does It Exist? (The Problem It Solves)
In a test suite with 50 API tests, every test sets the same base URL, the same Content-Type header, and the same Authorization token. That is 50 lines of identical setup. When the base URL changes (dev → QA → staging), you update 50 places. RequestSpecification collapses that into one object defined once, referenced everywhere.

## Where Most People Get Confused
- RequestSpecBuilder builds the spec; the resulting RequestSpecification is what you use in tests. They are two separate objects.
- You can MERGE specs: given(baseSpec).header("extra-header", "value") — the extra header gets added ON TOP of the base spec.
- ResponseSpecification only works within the .then() chain, not in .given().
- RestAssured.requestSpecification = spec sets a GLOBAL default — every test uses it automatically without specifying it. Use this carefully.

## Mental Model / Analogy
Think of a stamp machine. Instead of hand-stamping every envelope with your return address (repeating setup in each test), you configure the stamp machine once (build the spec) and then just run each envelope through it (reference the spec in each test).

## Core Mechanics (How It Actually Works)

Building a RequestSpecification:
RequestSpecification baseSpec = new RequestSpecBuilder()
    .setBaseUri("https://reqres.in")
    .setBasePath("/api")
    .setContentType("application/json")
    .addHeader("Authorization", "Bearer " + token)
    .build();

Using it in tests:
given(baseSpec)
    .pathParam("id", 2)
.when()
    .get("/users/{id}")
.then()
    .statusCode(200);

Building a ResponseSpecification:
ResponseSpecification commonResponseSpec = new ResponseSpecBuilder()
    .expectStatusCode(200)
    .expectHeader("Content-Type", containsString("application/json"))
    .expectResponseTime(lessThan(3000L))
    .build();

Using it in tests:
given(baseSpec)
.when()
    .get("/users/2")
.then()
    .spec(commonResponseSpec)              // applies all common assertions
    .body("data.id", equalTo(2));          // add test-specific assertions on top

## Syntax / API Reference

import io.restassured.builder.RequestSpecBuilder;
import io.restassured.builder.ResponseSpecBuilder;
import io.restassured.specification.RequestSpecification;
import io.restassured.specification.ResponseSpecification;

public class SpecFactory {

    public static RequestSpecification getBaseRequestSpec(String token) {
        return new RequestSpecBuilder()
            .setBaseUri("https://reqres.in")
            .setBasePath("/api")
            .setContentType("application/json")
            .addHeader("Authorization", "Bearer " + token)
            .build();
    }

    public static ResponseSpecification getBaseResponseSpec() {
        return new ResponseSpecBuilder()
            .expectStatusCode(200)
            .expectHeader("Content-Type", containsString("application/json"))
            .build();
    }
}

## Real-World Implementation Example
Scenario: A test framework with a shared base spec used across multiple test classes.

import io.restassured.builder.RequestSpecBuilder;
import io.restassured.builder.ResponseSpecBuilder;
import io.restassured.specification.RequestSpecification;
import io.restassured.specification.ResponseSpecification;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class SpecBasedTest {

    private RequestSpecification requestSpec;
    private ResponseSpecification responseSpec;

    @BeforeClass
    public void buildSpecs() {
        // Build once, reuse across all tests in this class
        requestSpec = new RequestSpecBuilder()
            .setBaseUri("https://reqres.in")
            .setBasePath("/api")
            .setContentType("application/json")
            .build();

        responseSpec = new ResponseSpecBuilder()
            .expectStatusCode(200)
            .expectHeader("Content-Type", containsString("application/json"))
            .expectResponseTime(lessThan(3000L))
            .build();
    }

    @Test
    public void getUser() {
        given(requestSpec)                    // use the pre-built spec
            .pathParam("id", 2)
        .when()
            .get("/users/{id}")
        .then()
            .spec(responseSpec)              // apply common response assertions
            .body("data.email", notNullValue());
    }

    @Test
    public void getUserList() {
        given(requestSpec)                   // same spec, no repetition
        .when()
            .get("/users")
        .then()
            .spec(responseSpec)
            .body("data", hasSize(greaterThan(0)));
    }
}

## Where Is This Used in Production?
In enterprise API test frameworks, RequestSpecification is typically set in a BaseTest class and inherited by all test classes. It is the professional way to avoid test code duplication. CI/CD pipelines swap out the base URL by passing an environment variable into the spec builder, making the same test suite run against dev, QA, and staging with zero code changes.

## Common Mistakes & How to Avoid Them

Mistake 1 — Rebuilding the spec in every test method:
// WRONG: The whole point of the spec is to define it once
@Test
public void test1() {
    RequestSpecification spec = new RequestSpecBuilder().setBaseUri("...").build();
    given(spec).when().get(...);
}
@Test
public void test2() {
    RequestSpecification spec = new RequestSpecBuilder().setBaseUri("...").build(); // duplicate!
}

// RIGHT: Build in @BeforeClass and store as an instance variable

Mistake 2 — Accidentally using ResponseSpecification in given():
// WRONG: ResponseSpec goes in .then(), not .given()
given(responseSpec).when().get("/users"); // compilation error

// RIGHT:
given(requestSpec).when().get("/users").then().spec(responseSpec);

## How This Connects to Other Topics
RequestSpecification is what makes building a real API test framework possible — it is used in the API Framework Design topic as the core of every "client" class. Combined with Authentication & Authorization, the spec carries the bearer token, so tests never touch credentials directly.

## Quick-Reference Cheat Sheet
| Task                              | Code                                              |
|-----------------------------------|---------------------------------------------------|
| Create request spec               | new RequestSpecBuilder()...build()                |
| Set base URI in spec              | .setBaseUri("https://...")                        |
| Set content type in spec          | .setContentType("application/json")               |
| Add header to spec                | .addHeader("key", "value")                        |
| Use request spec in test          | given(requestSpec)                                |
| Create response spec              | new ResponseSpecBuilder()...build()               |
| Expect status in response spec    | .expectStatusCode(200)                            |
| Use response spec in test         | .then().spec(responseSpec)                        |
| Add extra header on top of spec   | given(requestSpec).header("extra", "value")       |


═══════════════════════════════════════════════════
TOPIC 7: Path Parameters vs Query Parameters
═══════════════════════════════════════════════════

## What Is It?
Path parameters are variable parts embedded directly in the URL path that identify a specific resource. Query parameters are key-value pairs appended after a ? in the URL that filter, sort, or modify the results of a request.

## Why Does It Exist? (The Problem It Solves)
Without path parameters, you would need a separate endpoint for every possible resource (getUserById1, getUserById2, etc.). Path parameters let one endpoint handle all instances of a resource type. Without query parameters, you would need separate endpoints for "get all users sorted by name" and "get users on page 2" — query parameters let one endpoint cover all variations.

## Where Most People Get Confused
- Path parameters are part of the route and ALWAYS required. If you omit a path parameter, the URL is incomplete and will return 404.
- Query parameters are optional (most of the time) and do not change which endpoint is called — they modify what that endpoint returns.
- In Rest Assured: .pathParam("id", 5) + .get("/users/{id}") → /users/5 (the placeholder gets replaced).
- In Rest Assured: .queryParam("page", 2) + .get("/users") → /users?page=2 (appended automatically).
- Multiple query params are combined with &: ?page=2&size=10&sort=asc — Rest Assured handles this automatically when you chain multiple .queryParam() calls.

## Mental Model / Analogy
Path parameters are like a street address that uniquely identifies a building: 42 Main Street identifies exactly one building. You cannot leave out the number. Query parameters are like additional instructions to the delivery driver: "42 Main Street, leave at the side door, ring twice." The destination is the same; the instructions modify the delivery behavior.

## Core Mechanics (How It Actually Works)
URL structure:
https://api.example.com/users/{userId}/orders/{orderId}?status=pending&page=1

- {userId} and {orderId} are path parameters (part of the path, mandatory)
- status=pending and page=1 are query parameters (after ?, optional modifiers)

When to use each:
- Path parameter: when you are identifying a specific resource (GET /users/42, DELETE /products/7)
- Query parameter: when you are filtering, sorting, paginating, or searching (GET /users?role=admin&page=2)

## Syntax / API Reference

// Single path parameter
given()
    .pathParam("id", 42)
.when()
    .get("/users/{id}")
// Result URL: /users/42

// Multiple path parameters
given()
    .pathParam("userId", 5)
    .pathParam("orderId", 101)
.when()
    .get("/users/{userId}/orders/{orderId}")
// Result URL: /users/5/orders/101

// Single query parameter
given()
    .queryParam("page", 2)
.when()
    .get("/users")
// Result URL: /users?page=2

// Multiple query parameters
given()
    .queryParam("page", 2)
    .queryParam("size", 10)
    .queryParam("sort", "name")
.when()
    .get("/users")
// Result URL: /users?page=2&size=10&sort=name

// Combined — path + query params together
given()
    .pathParam("userId", 5)
    .queryParam("status", "active")
.when()
    .get("/users/{userId}/orders")
// Result URL: /users/5/orders?status=active

## Real-World Implementation Example
Scenario: A QA tests a user orders endpoint. They use a path parameter to identify the user, and query parameters to filter by order status and paginate the results.

import io.restassured.RestAssured;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class ParamTest {

    @BeforeClass
    public void setup() {
        RestAssured.baseURI = "https://reqres.in";
    }

    @Test
    public void getSpecificUser_PathParam() {
        // Path param: identifies the specific user by ID
        given()
            .pathParam("id", 3)         // replaces {id} in the URL
        .when()
            .get("/api/users/{id}")     // final URL: /api/users/3
        .then()
            .statusCode(200)
            .body("data.id", equalTo(3));
    }

    @Test
    public void getUsersOnPage2_QueryParam() {
        // Query param: controls which page of results to return
        given()
            .queryParam("page", 2)      // appended as ?page=2
        .when()
            .get("/api/users")          // final URL: /api/users?page=2
        .then()
            .statusCode(200)
            .body("page", equalTo(2))
            .body("data", hasSize(greaterThan(0)));
    }

    @Test
    public void getUsersFiltered_MultipleQueryParams() {
        // Multiple query params for filtering and pagination
        given()
            .queryParam("page", 1)
            .queryParam("per_page", 3)
        .when()
            .get("/api/users")          // final URL: /api/users?page=1&per_page=3
        .then()
            .statusCode(200)
            .body("per_page", equalTo(3));
    }
}

## Where Is This Used in Production?
Path parameters are universal in REST APIs — every CRUD operation (GET by ID, UPDATE by ID, DELETE by ID) uses them. Query parameters appear in list/search endpoints across every backend system: e-commerce product searches, admin dashboards with pagination, analytics APIs with date range filters.

## Common Mistakes & How to Avoid Them

Mistake 1 — Forgetting the placeholder {} in the URL:
// WRONG: pathParam is set but URL has no placeholder to replace
given().pathParam("id", 5).when().get("/users"); // id param is ignored! URL is /users

// RIGHT: The URL must contain the matching placeholder
given().pathParam("id", 5).when().get("/users/{id}"); // URL becomes /users/5

Mistake 2 — Using pathParam for a query parameter:
// WRONG: page is a query param but being treated as path param
given().pathParam("page", 2).when().get("/users/{page}"); // Makes URL /users/2 — wrong semantics

// RIGHT:
given().queryParam("page", 2).when().get("/users");

Mistake 3 — Manually building the query string in the URL:
// WRONG: Hardcoded query string (fragile, encoding issues)
given().when().get("/users?page=2&size=10");

// RIGHT: Use queryParam() — Rest Assured handles URL encoding properly
given().queryParam("page", 2).queryParam("size", 10).when().get("/users");

## How This Connects to Other Topics
Path and query parameters are used in every API test you write — they are fundamental to the Given-When-Then structure. Understanding the URL structure (from Topic 1 HTTP Fundamentals) is the prerequisite. The concept of path parameters maps directly to how REST resource hierarchies are designed.

## Quick-Reference Cheat Sheet
| Feature           | Path Parameter              | Query Parameter               |
|-------------------|-----------------------------|-------------------------------|
| Position in URL   | /users/{id}                 | /users?page=2                 |
| Required?         | Yes (defines the route)     | Usually optional              |
| Purpose           | Identify a specific resource| Filter / sort / paginate      |
| Rest Assured add  | .pathParam("id", 5)         | .queryParam("page", 2)        |
| Multiple values   | Chain .pathParam() calls    | Chain .queryParam() calls     |
| URL result example| /users/5                    | /users?page=2&size=10         |


═══════════════════════════════════════════════════
TOPIC 8: OOP Concepts — is-a / has-a, Encapsulation, Inheritance, Abstraction, Polymorphism
═══════════════════════════════════════════════════

## What Is It?
Object-Oriented Programming (OOP) is a way of organizing code around "objects" — bundles of related data and behavior — rather than around procedures or functions. The four pillars are Encapsulation (hide internal data), Inheritance (share behavior between classes), Abstraction (hide implementation complexity), and Polymorphism (one interface, many behaviors). The is-a and has-a relationships define HOW classes relate to each other.

## Why Does It Exist? (The Problem It Solves)
Procedural code becomes unmaintainable at scale — changing one function can break dozens of other functions. OOP gives you structure: classes act as contracts, inheritance eliminates duplicate code, encapsulation protects internal state from outside corruption, and polymorphism lets you write code that works with multiple types without rewriting it for each.

## Where Most People Get Confused
- is-a vs has-a: is-a means inheritance (a Dog IS-A Animal). has-a means composition (a Car HAS-A Engine). Choosing the wrong one leads to fragile code — prefer has-a (composition) over is-a (inheritance) when in doubt.
- Encapsulation is not just "make fields private." It is about controlling access WITH a purpose — validating inputs in setters, computing derived values in getters.
- Abstraction and Encapsulation are often confused: Encapsulation = HIDING data. Abstraction = HIDING complexity/implementation. A car hides its fuel tank (encapsulation) and hides how the engine works (abstraction).
- Runtime polymorphism requires method overriding AND a parent-type reference: Parent p = new Child(). Without the parent-type reference, it is just a normal method call.

## Mental Model / Analogy
Think of a TV remote.
- Encapsulation: The battery compartment is sealed. You interact via defined buttons (getters/setters), not by touching the circuit board directly.
- Abstraction: You press "Volume Up" without knowing the electronic signal it sends. The complexity is hidden.
- Inheritance: A SmartRemote inherits all buttons from a BasicRemote and adds streaming buttons.
- Polymorphism: You can control any TV brand with the same "VolumeUp" concept even though each brand implements it differently internally.
- is-a: SmartRemote IS-A BasicRemote.
- has-a: TV HAS-A RemoteControl.

## Core Mechanics (How It Actually Works)

IS-A Relationship (Inheritance):
public class Animal {
    public void eat() { System.out.println("Animal eats"); }
}
public class Dog extends Animal {  // Dog IS-A Animal
    public void bark() { System.out.println("Dog barks"); }
}
Dog d = new Dog();
d.eat();  // inherited from Animal
d.bark(); // Dog's own method

HAS-A Relationship (Composition — preferred over inheritance when possible):
public class Engine {
    public void start() { System.out.println("Engine starts"); }
}
public class Car {                   // Car HAS-A Engine
    private Engine engine = new Engine(); // composition
    public void startCar() {
        engine.start(); // delegates to Engine
    }
}
// Weak coupling: Car does not know HOW Engine works internally

ENCAPSULATION:
public class Employee {
    private int salary; // private = hidden from outside

    public int getSalary() {       // controlled READ access
        return salary;
    }
    public void setSalary(int salary) {  // controlled WRITE access with validation
        if (salary < 0) {
            throw new IllegalArgumentException("Salary cannot be negative");
        }
        this.salary = salary;
    }
}
// The benefit: outside code cannot set salary = -50000. The setter enforces the rule.

RUNTIME POLYMORPHISM:
public class Animal {
    public void makeSound() { System.out.println("Some sound"); }
}
public class Dog extends Animal {
    @Override
    public void makeSound() { System.out.println("Woof"); } // overrides parent
}
public class Cat extends Animal {
    @Override
    public void makeSound() { System.out.println("Meow"); } // overrides parent
}

// Polymorphism in action — same reference type, different runtime behavior
Animal a1 = new Dog(); // parent reference, child object
Animal a2 = new Cat();
a1.makeSound(); // Woof   (decided at runtime based on actual object type)
a2.makeSound(); // Meow   (decided at runtime based on actual object type)

ABSTRACTION:
public abstract class Shape {
    public abstract double area(); // subclasses MUST implement this
    public void display() {        // concrete method available to all
        System.out.println("Area: " + area());
    }
}
public class Circle extends Shape {
    private double radius;
    public Circle(double radius) { this.radius = radius; }
    @Override
    public double area() { return Math.PI * radius * radius; }
}

## Real-World Implementation Example
Scenario: An API test framework demonstrates all four OOP pillars — encapsulation in a config class, abstraction in a base client, inheritance in specific API clients, and polymorphism when executing different HTTP methods.

// Encapsulation — Config class hides raw properties
public class AppConfig {
    private static final String BASE_URL = "https://reqres.in"; // hidden
    private static final String TOKEN = "test-token";           // hidden

    public static String getBaseUrl() { return BASE_URL; }     // controlled access
    public static String getAuthHeader() { return "Bearer " + TOKEN; }
}

// Abstraction — Base client defines the contract, hides setup
public abstract class BaseApiClient {
    protected io.restassured.specification.RequestSpecification spec;

    public BaseApiClient() {
        spec = new io.restassured.builder.RequestSpecBuilder()
                .setBaseUri(AppConfig.getBaseUrl())
                .addHeader("Authorization", AppConfig.getAuthHeader())
                .setContentType("application/json")
                .build();
    }

    // Subclasses define what operations they support (abstraction)
    public abstract Object getById(int id);
}

// Inheritance + Polymorphism — UserClient IS-A BaseApiClient
public class UserClient extends BaseApiClient {  // IS-A BaseApiClient

    @Override
    public Object getById(int id) {  // runtime polymorphism
        return io.restassured.RestAssured
            .given(spec)
            .pathParam("id", id)
            .when()
            .get("/api/users/{id}");
    }
}

## Where Is This Used in Production?
Every Java framework uses OOP. Selenium's WebDriver is a polymorphism example — ChromeDriver, FirefoxDriver, EdgeDriver all implement the same WebDriver interface. Rest Assured uses the Builder pattern (which relies on OOP). The Page Object Model in Selenium uses inheritance (BasePage extended by all page classes) and encapsulation (locators as private fields).

## Common Mistakes & How to Avoid Them

Mistake 1 — Using is-a when has-a is more appropriate:
// WRONG: An Employee IS-A Address? Makes no semantic sense
public class Employee extends Address { ... }

// RIGHT: An Employee HAS-A Address
public class Employee {
    private Address address; // composition — much more sensible
}

Mistake 2 — Confusing compile-time and runtime in polymorphism:
// The DECLARED type (Animal) determines what methods are ACCESSIBLE at compile time
// The ACTUAL type (Dog) determines which IMPLEMENTATION runs at runtime
Animal a = new Dog();
a.bark(); // COMPILE ERROR — Animal reference does not have bark()
a.makeSound(); // RUNS Dog's makeSound() at runtime — that is polymorphism

Mistake 3 — Empty setters (encapsulation with no validation = no benefit):
// WRONG: No validation — why bother making it private?
public void setAge(int age) { this.age = age; } // age = -999 would be accepted

// RIGHT: Add validation to justify the encapsulation
public void setAge(int age) {
    if (age < 0 || age > 150) throw new IllegalArgumentException("Invalid age: " + age);
    this.age = age;
}

## How This Connects to Other Topics
Runtime polymorphism is the foundation of method overriding (next topic). Encapsulation is what justifies getters and setters — without understanding this, Java interview questions about "why private fields?" make no sense. Abstraction via abstract classes connects directly to the Abstract Classes vs Interfaces topic. Composition (has-a) is the OOP principle behind the Builder and Factory design patterns.

## Quick-Reference Cheat Sheet
| Concept       | Definition                          | Java Keyword/Mechanism     |
|---------------|-------------------------------------|----------------------------|
| Encapsulation | Hide data, control access           | private fields + get/set   |
| Abstraction   | Hide implementation complexity      | abstract class, interface  |
| Inheritance   | Reuse and extend behavior           | extends                    |
| Polymorphism  | One interface, many implementations | @Override, parent reference|
| is-a          | Inheritance relationship            | class Dog extends Animal   |
| has-a         | Composition relationship            | class Car { Engine e; }    |


═══════════════════════════════════════════════════
TOPIC 9: Abstract Classes vs Interfaces
═══════════════════════════════════════════════════

## What Is It?
An abstract class is a class that cannot be instantiated directly and may contain both abstract methods (no body — subclasses must implement) and concrete methods (with a body — subclasses inherit). An interface is a contract that defines a set of methods a class agrees to implement. Before Java 8, interfaces could only have abstract methods. Since Java 8, interfaces can also have default and static methods.

## Why Does It Exist? (The Problem It Solves)
Abstract classes solve the "partial template" problem: you want to define common behavior that all subclasses share, plus force them to implement their own specific behavior. Interfaces solve the "multiple contract" problem: a class can only extend ONE class but can implement MULTIPLE interfaces — giving you flexibility when a class needs to fulfill multiple roles.

## Where Most People Get Confused
- You CAN have an abstract class with only concrete methods. It is unusual but valid. The point is to prevent direct instantiation while sharing common behavior.
- You CANNOT instantiate an abstract class with new: new AbstractClass() is a compile error. But you CAN create an anonymous class or a subclass instance.
- Abstract classes DO have constructors. The constructor is called via super() when a subclass is instantiated. The abstract class constructor initializes shared state.
- The Diamond Problem: if two parent classes have the same method and Java allowed multiple class inheritance, which implementation does the child get? Java solves this by disallowing multiple class inheritance (but allowing multiple interface implementation).
- Default methods in interfaces (Java 8+) were introduced because adding a new method to an interface would break ALL existing implementing classes. Default methods provide a backward-compatible implementation that existing classes can optionally override.

## Mental Model / Analogy
An abstract class is like a car blueprint. The blueprint says all cars MUST have an engine (abstract — you must specify), and provides a steering wheel design that all cars share (concrete — already implemented). You cannot drive the blueprint itself — you must build a specific car from it.

An interface is like a certification. A driver can be certified for trucks AND motorcycles AND boats — multiple certifications (interfaces). Each certification says "you can operate this type of vehicle" but does not tell you HOW you do it.

## Core Mechanics (How It Actually Works)

Abstract Class:
public abstract class Vehicle {
    private String brand;  // concrete state

    public Vehicle(String brand) {   // constructor — called via super()
        this.brand = brand;
    }

    public String getBrand() { return brand; } // concrete method — inherited

    public abstract void startEngine();  // abstract — subclass MUST implement
}

public class Car extends Vehicle {
    public Car(String brand) {
        super(brand);  // calls Vehicle's constructor
    }

    @Override
    public void startEngine() {         // must implement the abstract method
        System.out.println(getBrand() + " car engine started");
    }
}

// Vehicle v = new Vehicle("Ford"); // COMPILE ERROR — cannot instantiate abstract class
Vehicle v = new Car("Ford");         // OK — Car is a concrete subclass
v.startEngine(); // Ford car engine started

Interface (pre-Java 8 style):
public interface Payable {
    double calculatePay();  // implicitly public abstract
}
public interface Taxable {
    double calculateTax(); // implicitly public abstract
}

// A class can implement MULTIPLE interfaces
public class Employee implements Payable, Taxable {
    @Override
    public double calculatePay() { return 50000.0; }

    @Override
    public double calculateTax() { return calculatePay() * 0.2; }
}

Interface with Default Method (Java 8+):
public interface Logger {
    void log(String message);  // abstract — must implement

    default void logInfo(String message) {  // default — implementing classes get this free
        System.out.println("[INFO] " + message);
    }

    static Logger getConsoleLogger() {  // static — called on interface directly
        return message -> System.out.println(message); // lambda implementation
    }
}

Why default methods were introduced in Java 8:
// Before Java 8: adding a new method to a published interface BROKE all implementing classes
// Java 8 solution: add as default so existing code continues to work unmodified
// Example: Iterable.forEach() was added as a default method — all existing Iterable implementations
// automatically got it without needing to update their code

## Syntax / API Reference

Feature              | Abstract Class              | Interface
---------------------|-----------------------------|---------------------------
Instantiate directly | No                          | No
Constructor          | Yes                         | No (interface has no constructor)
State (fields)       | Yes (any access modifier)   | Only public static final constants
Method body          | Yes (concrete + abstract)   | abstract + default + static (Java 8+)
Extends/Implements   | extends (only one)          | implements (multiple allowed)
Multiple inheritance | Not supported               | Supported (implements A, B, C)
Access modifiers     | Any                         | public only (implicitly)

When to use abstract class vs interface:
- Abstract class: when classes share BOTH state (fields) and behavior, and there is a clear "is-a" relationship.
- Interface: when you want to define a capability that unrelated classes can share, or when a class needs multiple contracts.

## Real-World Implementation Example
Scenario: An automation framework uses an abstract BasePage class (shared state + helper methods) and a Clickable interface (a capability some pages have).

// Interface — a capability
public interface Clickable {
    void clickSubmitButton();  // any page with a submit button implements this

    default void waitAndClick(String elementDescription) { // default utility
        System.out.println("Waiting for " + elementDescription + " to be clickable...");
        clickSubmitButton();
    }
}

// Abstract class — shared base for all page objects
public abstract class BasePage {
    protected org.openqa.selenium.WebDriver driver; // shared state

    public BasePage(org.openqa.selenium.WebDriver driver) { // constructor
        this.driver = driver;
    }

    public String getPageTitle() {  // concrete — all pages inherit this
        return driver.getTitle();
    }

    public abstract boolean isLoaded(); // abstract — every page defines its own loading condition
}

// Concrete page — extends abstract class AND implements interface
public class LoginPage extends BasePage implements Clickable {

    public LoginPage(org.openqa.selenium.WebDriver driver) {
        super(driver);  // calls BasePage constructor
    }

    @Override
    public boolean isLoaded() {  // mandatory override
        return driver.getCurrentUrl().contains("/login");
    }

    @Override
    public void clickSubmitButton() {  // mandatory from Clickable interface
        driver.findElement(org.openqa.selenium.By.id("loginBtn")).click();
    }
}

## Where Is This Used in Production?
The entire Java Collections Framework is built on interfaces: List, Map, Set are interfaces; ArrayList, HashMap, TreeSet are concrete classes. Selenium's WebDriver is an interface — ChromeDriver and FirefoxDriver implement it, which is why your test code works with any driver without changing a line. JUnit's annotations rely on interfaces internally.

## Common Mistakes & How to Avoid Them

Mistake 1 — Trying to instantiate an abstract class:
// WRONG:
Vehicle v = new Vehicle("Ford"); // COMPILE ERROR

// RIGHT:
Vehicle v = new Car("Ford"); // use a concrete subclass

Mistake 2 — Forgetting that interfaces cannot have constructors:
// WRONG:
public interface MyInterface {
    MyInterface() {} // COMPILE ERROR — interfaces have no constructors
}

// RIGHT: Constructors only exist in classes (abstract or concrete)

Mistake 3 — Always choosing interface when abstract class is more appropriate:
// If subclasses share common fields (e.g., driver, url, config)
// an interface cannot hold them
// Use abstract class when shared STATE is needed, not just shared behavior

## How This Connects to Other Topics
Interfaces are the foundation of Functional Interfaces (Java 8 topic) — a functional interface is simply an interface with exactly one abstract method. Abstract classes connect to the Constructor discussion — understanding why an abstract class has a constructor despite not being instantiable directly. The is-a vs has-a decision from the OOP topic feeds directly into choosing between inheritance (abstract class) and composition.

## Quick-Reference Cheat Sheet
| Question                              | Answer                             |
|---------------------------------------|------------------------------------|
| Can abstract class have constructors? | Yes — called via super()           |
| Can interface have constructors?      | No                                 |
| Can abstract class have concrete methods? | Yes                            |
| Multiple inheritance for classes?     | No (only one extends)              |
| Multiple interfaces?                  | Yes (implements A, B, C)           |
| Java 8 interface additions            | default methods, static methods    |
| Why default methods in interfaces?    | Backward compatibility             |
| Diamond Problem solution in Java      | No multiple class inheritance      |
| When to use abstract class            | Shared state + partial implementation |
| When to use interface                 | Multiple capabilities, no shared state |


═══════════════════════════════════════════════════
TOPIC 10: Method Overloading and Method Overriding
═══════════════════════════════════════════════════

## What Is It?
Method overloading means having multiple methods with the SAME name but DIFFERENT parameter lists in the same class. The compiler picks the right one based on the arguments you pass at compile time. Method overriding means a subclass provides its OWN implementation of a method that already exists in the parent class, using the SAME name, return type, and parameter list. The JVM picks the right one at runtime based on the actual object type.

## Why Does It Exist? (The Problem It Solves)
Overloading eliminates the need for awkward method names like printInt(), printString(), printDouble() — you just have one print() method that handles different types. Overriding enables runtime polymorphism — the core mechanism that lets you write generic code that works with any subtype without knowing the specific type at compile time.

## Where Most People Get Confused
- Overloading is a compile-time decision. Overriding is a runtime decision. This is the single most important distinction.
- Return type ALONE does not create an overload. void print() and int print() in the same class is a COMPILE ERROR.
- Parameter ORDER matters for overloading: method(int a, String b) and method(String b, int a) ARE different overloads.
- Static methods CANNOT be overridden — they are associated with the class, not the instance. If a subclass defines the same static method, it is called method HIDING, not overriding. The method called depends on the reference type, not the runtime type.
- Covariant return type: in Java 5+, an overriding method CAN return a subtype of the parent method's return type. Example: parent returns Animal, child can return Dog (which IS-A Animal).
- Access modifier rule: an overriding method CANNOT be more restrictive than the parent. If parent is public, child must be public too (not protected or private). Reason: the parent's contract promises a certain visibility — reducing it would break code that calls the method via a parent reference.

## Mental Model / Analogy
Overloading is like a restaurant with a menu that has different-sized coffees: order("small"), order("medium"), order("large") — same word "order," different parameters, decided right away by the waiter who hears your words.
Overriding is like a franchise restaurant. The corporate headquarters (parent class) defines that every location must serve "the standard burger." Each franchise location (subclass) makes the burger its own way, but to the customer (calling code), they are all just "ordering a burger."

## Core Mechanics (How It Actually Works)

METHOD OVERLOADING:
public class Calculator {
    // Three overloads of add() — same name, different parameters
    public int add(int a, int b) {
        return a + b;
    }

    public double add(double a, double b) { // different parameter types
        return a + b;
    }

    public int add(int a, int b, int c) { // different parameter count
        return a + b + c;
    }

    // NOTE: This would be a COMPILE ERROR — same name + same params, only return type differs
    // public double add(int a, int b) { return a + b; } // ERROR!
}

Calculator c = new Calculator();
c.add(2, 3);        // calls add(int, int) — compiler decides at compile time
c.add(2.5, 3.5);    // calls add(double, double)
c.add(1, 2, 3);     // calls add(int, int, int)

PARAMETER ORDER MATTERS IN OVERLOADING:
public void process(int a, String b) { ... }
public void process(String b, int a) { ... } // valid separate overload
// These ARE different — the parameter types are the same but in different order

METHOD OVERRIDING:
public class Animal {
    public String makeSound() { return "Generic sound"; }
}

public class Dog extends Animal {
    @Override                          // annotation is optional but STRONGLY recommended
    public String makeSound() { return "Woof"; } // same name, return type, params
}

public class Cat extends Animal {
    @Override
    public String makeSound() { return "Meow"; }
}

// Runtime polymorphism in action
Animal a = new Dog();
System.out.println(a.makeSound()); // "Woof" — runtime picks Dog's version

COVARIANT RETURN TYPES:
public class AnimalFactory {
    public Animal create() { return new Animal(); }
}
public class DogFactory extends AnimalFactory {
    @Override
    public Dog create() { return new Dog(); } // Dog is a subtype of Animal — OK in Java 5+
}

STATIC METHOD HIDING (not overriding):
public class Parent {
    public static void greet() { System.out.println("Hello from Parent"); }
}
public class Child extends Parent {
    public static void greet() { System.out.println("Hello from Child"); } // hiding, not overriding
}
Parent p = new Child();
p.greet(); // "Hello from Parent" — static call uses REFERENCE type, not runtime type
// This surprises almost everyone the first time!

WHAT CANNOT BE OVERRIDDEN:
- static methods (method hiding instead)
- final methods (compiler error if you try)
- private methods (not inherited, so nothing to override)
- Constructors (constructors are not inherited)

## Syntax / API Reference

// Overloading rules checklist:
// 1. Same method name
// 2. Different parameter list (type, count, OR order)
// 3. Return type can be anything — but return type ALONE does not create an overload

// Overriding rules checklist:
// 1. Same method name
// 2. Same parameter list (exact match)
// 3. Return type: same OR covariant subtype (Java 5+)
// 4. Access modifier: same OR less restrictive (can widen, not narrow)
// 5. Cannot override: static, final, private methods
// 6. @Override annotation — use it always (compiler will catch mistakes)

## Real-World Implementation Example
Scenario: A Selenium framework uses overloading in a utility class (multiple ways to fill forms) and overriding in the page object hierarchy (each page defines its own loading condition).

// OVERLOADING — multiple ways to type into an element
public class ElementUtils {

    // Type by WebElement reference
    public void typeText(org.openqa.selenium.WebElement element, String text) {
        element.clear();
        element.sendKeys(text);
    }

    // Type by CSS selector string
    public void typeText(org.openqa.selenium.WebDriver driver, String cssSelector, String text) {
        org.openqa.selenium.WebElement el = driver.findElement(
            org.openqa.selenium.By.cssSelector(cssSelector));
        el.clear();
        el.sendKeys(text);
    }

    // Type and then press Enter — extra parameter, different behavior
    public void typeText(org.openqa.selenium.WebElement element, String text, boolean pressEnter) {
        element.clear();
        element.sendKeys(text);
        if (pressEnter) element.sendKeys(org.openqa.selenium.Keys.ENTER);
    }
}

// OVERRIDING — each page defines its own "is loaded?" check
public abstract class BasePage {
    protected org.openqa.selenium.WebDriver driver;
    public BasePage(org.openqa.selenium.WebDriver driver) { this.driver = driver; }
    public abstract boolean isLoaded(); // each subclass must override
}

public class LoginPage extends BasePage {
    public LoginPage(org.openqa.selenium.WebDriver driver) { super(driver); }

    @Override
    public boolean isLoaded() {   // LoginPage's own definition
        return driver.getCurrentUrl().contains("/login");
    }
}

public class DashboardPage extends BasePage {
    public DashboardPage(org.openqa.selenium.WebDriver driver) { super(driver); }

    @Override
    public boolean isLoaded() {   // DashboardPage's own definition — completely different logic
        return driver.findElements(
            org.openqa.selenium.By.id("dashboard-header")).size() > 0;
    }
}

## Where Is This Used in Production?
Java's System.out.println() is overloaded for every primitive type and String. The Selenium WebDriver.findElement() is overloaded (though in this case it uses a By parameter). Overriding is the mechanism behind every polymorphic framework design — JUnit's test lifecycle methods use overriding, Selenium's WebDriver implementations use overriding.

## Common Mistakes & How to Avoid Them

Mistake 1 — Thinking @Override is mandatory:
// @Override is not required but ALWAYS use it
// Without it, a typo in the method name creates a NEW method silently — not an override
public class Dog extends Animal {
    public String makeSond() { return "Woof"; } // typo! This is a NEW method, not an override
    // No compile error without @Override
}
// With @Override:
@Override
public String makeSond() { return "Woof"; } // COMPILE ERROR — "makeSond" does not exist in parent

Mistake 2 — Trying to make an overriding method more restrictive:
public class Animal {
    public void eat() { ... }
}
public class Dog extends Animal {
    @Override
    protected void eat() { ... } // COMPILE ERROR — cannot reduce from public to protected
}

Mistake 3 — Expecting overriding behavior from a static method:
Animal a = new Dog();
// Even though a points to a Dog, calling a static method uses Animal's version
// Static dispatch is based on reference type, NOT runtime type

## How This Connects to Other Topics
Overriding is the mechanism that makes runtime polymorphism work — connect this back to the Polymorphism section. The static keyword rules (static methods cannot be overridden) connect to the OOP Keywords topic. Covariant return types are used internally in the Builder pattern, where each builder method returns the concrete builder type rather than just the parent type.

## Quick-Reference Cheat Sheet
| Feature                | Overloading                    | Overriding                     |
|------------------------|--------------------------------|--------------------------------|
| Decision time          | Compile time                   | Runtime                        |
| Location               | Same class                     | Subclass                       |
| Method name            | Same                           | Same                           |
| Parameters             | Different (type/count/order)   | Exactly the same               |
| Return type            | Can differ freely              | Same or covariant subtype      |
| Access modifier        | Can differ freely              | Same or less restrictive only  |
| Works with static?     | Yes                            | No (method hiding instead)     |
| Works with final?      | Yes                            | No — compile error             |
| @Override needed?      | Not applicable                 | Not required but always use it |
