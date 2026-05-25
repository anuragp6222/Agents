
═══════════════════════════════════════════════════
TOPIC 1: API & HTTP Fundamentals
═══════════════════════════════════════════════════

## What Is It?
An API (Application Programming Interface) is a contract that lets two software programs talk to each other. HTTP (HyperText Transfer Protocol) is the language they use to have that conversation over the internet. REST (Representational State Transfer) is a set of rules that decide how that conversation should be structured.

## Why Does It Exist? (The Problem It Solves)
Before APIs, if you wanted your app to show the weather, you had to build a weather system yourself. APIs let you reuse someone else's data and logic. HTTP gave us a universal, stateless way to transfer data — no persistent connection needed. REST gave us predictable, resource-based URLs instead of random method names.

## Where Most People Get Confused
- Confusing API with HTTP: HTTP is the transport layer. An API is the contract. You can have an API over other transports, but REST APIs always use HTTP.
- Thinking REST is a protocol: REST is an architectural style, not a protocol. HTTP is the protocol.
- Misreading status codes: 401 means "who are you?" (not authenticated). 403 means "I know who you are, but you cannot do this" (not authorized).
- Thinking 2xx always means success: 204 means success but NO content in the body — asserting on body content after a DELETE that returns 204 will fail.
- Confusing path parameters and query parameters in the URL structure.

## Mental Model / Analogy
Think of a restaurant. The MENU is the API — it lists what you can order and how to ask for it. The WAITER is HTTP — the messenger who carries your request to the kitchen and brings back the response. REST is the rule that says every item on the menu has a unique name (URL) and you order using standard verbs: "GET me the burger", "POST a new order", "DELETE my reservation."

## Core Mechanics (How It Actually Works)
An HTTP request has four parts:
1. Method (verb): GET, POST, PUT, PATCH, DELETE
2. URL: protocol + host + path + optional query string. Example: https://api.example.com/users/42?format=json
3. Headers: key-value metadata (Content-Type, Authorization, Accept)
4. Body: data payload — only present in POST, PUT, PATCH

An HTTP response has three parts:
1. Status line: HTTP version + status code + reason phrase (e.g., HTTP/1.1 200 OK)
2. Headers: metadata about the response (Content-Type, Cache-Control)
3. Body: the actual data (usually JSON or XML)

HTTP Methods Cheat Sheet:
- GET    — Read a resource. No body in request. Idempotent.
- POST   — Create a resource. Has a body. NOT idempotent.
- PUT    — Replace the whole resource. Idempotent.
- PATCH  — Update part of a resource. Idempotent.
- DELETE — Remove a resource. Idempotent.

Idempotent means calling it multiple times has the same result as calling it once.

Status Code Groups:
- 1xx: Informational (rarely seen in API testing)
- 2xx: Success — 200 OK, 201 Created, 204 No Content
- 3xx: Redirect — 301 Moved Permanently, 302 Found
- 4xx: Client error — 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 405 Method Not Allowed
- 5xx: Server error — 500 Internal Server Error, 503 Service Unavailable

JSON vs XML:
JSON uses key-value pairs in curly braces: {"name": "Anurag", "age": 25}
XML uses tags: <user><name>Anurag</name><age>25</age></user>
REST APIs almost always use JSON today. JSON is lighter, easier to parse in Java.

## Syntax / API Reference
URL anatomy: https://api.example.com/users/{id}?sort=asc&page=2
- https://            — protocol
- api.example.com     — host
- /users/{id}         — path (id is a path parameter)
- ?sort=asc&page=2    — query string (query parameters)

## Real-World Implementation Example
Scenario: A junior QA tests a user registration endpoint. They need to verify the correct status code, response body, and error handling.

// Endpoint under test:
// POST https://reqres.in/api/users
// Request body: {"name": "Anurag", "job": "QA Engineer"}
// Expected response: 201 Created, body contains "id" and "createdAt"

// No code yet — this is the conceptual layer.
// The URL structure: base URL = https://reqres.in
//                   path     = /api/users
//                   method   = POST
//                   headers  = Content-Type: application/json
//                   body     = JSON payload

Status codes you MUST know for interviews:
- 200: Everything worked, response has a body
- 201: Resource created (POST success)
- 204: Success, no body (common for DELETE)
- 400: Your request was malformed (wrong JSON, missing required field)
- 401: Missing or invalid credentials/token
- 403: You are authenticated but do not have permission
- 404: Resource not found at that URL
- 405: You used the wrong HTTP method (e.g., GET on a POST-only endpoint)
- 500: Something crashed on the server side

## Where Is This Used in Production?
Every REST API in the world uses these fundamentals. Stripe's payment API, Twitter's timeline API, your company's internal microservices — all follow HTTP + REST conventions. When you write a Rest Assured test, every line you write maps directly to one of these fundamentals.

## Common Mistakes & How to Avoid Them

Mistake 1 — Asserting body on a 204 response:
// WRONG: A 204 DELETE response has no body
response.then().statusCode(204).body("id", equalTo(5)); // This will throw an error

// RIGHT: Only assert what exists
response.then().statusCode(204);

Mistake 2 — Confusing 401 and 403:
// 401 = add/fix your token
// 403 = your token is valid but you lack permission (wrong role, wrong scope)
// These need DIFFERENT fixes — do not treat them the same

Mistake 3 — Sending a body with GET:
// REST best practice: GET requests must NOT have a body
// If you need to filter, use query parameters: GET /users?role=admin

## How This Connects to Other Topics
Understanding HTTP status codes is the foundation of Rest Assured assertions — every .statusCode() call you write references this. The URL structure (path vs query parameters) maps directly to how you build requests in Rest Assured using .pathParam() and .queryParam().

## Quick-Reference Cheat Sheet
| Method  | Purpose         | Has Body? | Idempotent? |
|---------|-----------------|-----------|-------------|
| GET     | Read            | No        | Yes         |
| POST    | Create          | Yes       | No          |
| PUT     | Full replace    | Yes       | Yes         |
| PATCH   | Partial update  | Yes       | Yes         |
| DELETE  | Remove          | No        | Yes         |

| Code | Meaning                  |
|------|--------------------------|
| 200  | OK                       |
| 201  | Created                  |
| 204  | No Content               |
| 400  | Bad Request              |
| 401  | Unauthorized (no/bad token) |
| 403  | Forbidden (no permission)|
| 404  | Not Found                |
| 405  | Method Not Allowed       |
| 500  | Internal Server Error    |


═══════════════════════════════════════════════════
TOPIC 2: Rest Assured — Core Syntax and Request Building
═══════════════════════════════════════════════════

## What Is It?
Rest Assured is a Java library that lets you write HTTP API tests in a readable, fluent style. "Fluent" means you chain method calls together like a sentence. The core structure is Given-When-Then, which mirrors how humans describe test scenarios: given these preconditions, when this action happens, then expect this result.

## Why Does It Exist? (The Problem It Solves)
Before Rest Assured, Java developers used HttpURLConnection or Apache HttpClient to test APIs — both require 30–50 lines of boilerplate just to send one GET request and read the response. Rest Assured collapses that into 5–10 lines and adds built-in assertion support on top.

## Where Most People Get Confused
- The static import confusion: given(), when(), then() look like they appear from nowhere. They are static methods from io.restassured.RestAssured — the static import makes them available without a class prefix.
- given() does not mean "execute the request." It sets up the request. The actual call happens at .get(), .post(), etc.
- Chaining order matters: given() → when() → then(). Mixing up the order causes compilation errors.
- baseURI vs basePath: baseURI is the server (https://api.example.com), basePath is a prefix path (/api/v1). Both are optional but help avoid repeating yourself.
- RestAssured.baseURI sets it globally for all tests. Resetting it between tests is the developer's responsibility.

## Mental Model / Analogy
Think of placing a food order online. Given (filling your cart and entering your address = setting up request headers, body, params), When (clicking "Place Order" = sending the actual HTTP method), Then (checking your order confirmation email = asserting the response). Each step is separate and in order.

## Core Mechanics (How It Actually Works)
Maven dependency (add to pom.xml):
<dependency>
    <groupId>io.rest-assured</groupId>
    <artifactId>rest-assured</artifactId>
    <version>5.4.0</version>
    <scope>test</scope>
</dependency>

Static imports needed at the top of every test file:
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

The Given-When-Then skeleton:
given()          // request setup (headers, body, params, auth)
    .header(...)
    .body(...)
.when()          // the HTTP call
    .get("/endpoint")
.then()          // response assertions
    .statusCode(200)
    .body("field", equalTo("value"));

## Syntax / API Reference

// Setting global base URI (do this in @BeforeClass or @BeforeSuite)
RestAssured.baseURI = "https://reqres.in";
RestAssured.basePath = "/api";

// Path parameter: replaces {id} in the URL
given()
    .pathParam("id", 2)
.when()
    .get("/users/{id}")

// Query parameter: appended as ?page=2
given()
    .queryParam("page", 2)
.when()
    .get("/users")

// Headers
given()
    .header("Content-Type", "application/json")
    .header("Accept", "application/json")
// OR shorthand:
    .contentType("application/json")
    .accept("application/json")

// Authorization header
given()
    .header("Authorization", "Bearer eyJhbGc...")

// Request body as a String
given()
    .body("{\"name\": \"Anurag\", \"job\": \"QA\"}")

## Real-World Implementation Example
Scenario: A junior QA writes their first complete GET and POST test against reqres.in (a free public test API).

import io.restassured.RestAssured;
import io.restassured.response.Response;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class UserApiTest {

    @BeforeClass
    public void setup() {
        // Set once, used by all tests in this class
        RestAssured.baseURI = "https://reqres.in";
        RestAssured.basePath = "/api";
    }

    @Test
    public void testGetSingleUser() {
        given()
            .pathParam("id", 2)                // replaces {id} in the URL
        .when()
            .get("/users/{id}")                // sends GET https://reqres.in/api/users/2
        .then()
            .statusCode(200)                   // assert HTTP 200
            .body("data.id", equalTo(2))       // assert id field in JSON response
            .body("data.email", notNullValue()); // assert email exists
    }

    @Test
    public void testCreateUser() {
        String requestBody = "{\"name\": \"Anurag\", \"job\": \"QA Engineer\"}";

        given()
            .contentType("application/json")   // tells server we are sending JSON
            .body(requestBody)                 // the JSON payload
        .when()
            .post("/users")                    // sends POST https://reqres.in/api/users
        .then()
            .statusCode(201)                   // 201 = resource was created
            .body("name", equalTo("Anurag"))   // assert the name echoed back
            .body("id", notNullValue());       // assert server assigned an ID
    }
}

## Where Is This Used in Production?
Rest Assured is the industry standard for Java-based API test automation. Companies using Spring Boot microservices, AWS Lambda APIs, or any REST backend use Rest Assured in their QA suites. It integrates natively with TestNG and JUnit, making it a first-class citizen in Maven-based CI pipelines.

## Common Mistakes & How to Avoid Them

Mistake 1 — Forgetting static imports:
// WRONG: Given is not recognized, compilation error
Given().when().get("/users"); // Capital G - this won't work

// RIGHT: Use lowercase after static import of RestAssured.*
given().when().get("/users");

Mistake 2 — Not setting Content-Type for POST:
// WRONG: Body sent but server rejects it (400 Bad Request)
given().body("{\"name\": \"test\"}").when().post("/users");

// RIGHT: Always declare content type with a body
given()
    .contentType("application/json")
    .body("{\"name\": \"test\"}")
.when()
    .post("/users");

Mistake 3 — Setting baseURI in every test instead of once:
// WRONG: Repeated in every test method
given().baseUri("https://reqres.in").when().get("/api/users");

// RIGHT: Set globally once in @BeforeClass
RestAssured.baseURI = "https://reqres.in";

## How This Connects to Other Topics
given() returns a RequestSpecification — understanding this object is key to the RequestSpecBuilder topic. The .body() method is where serialization comes in (sending POJOs instead of raw strings). The .then() assertions use Hamcrest matchers covered in the next topic.

## Quick-Reference Cheat Sheet
| Task                  | Rest Assured Code                              |
|-----------------------|------------------------------------------------|
| Set base URL globally | RestAssured.baseURI = "https://..."            |
| Path parameter        | .pathParam("id", 5) + .get("/users/{id}")      |
| Query parameter       | .queryParam("page", 2)                         |
| Request header        | .header("key", "value")                        |
| Content-Type shorthand| .contentType("application/json")               |
| Auth header           | .header("Authorization", "Bearer " + token)    |
| Request body          | .body(stringOrPojo)                            |
| Send GET              | .when().get("/path")                           |
| Send POST             | .when().post("/path")                          |
| Assert status code    | .then().statusCode(200)                        |


═══════════════════════════════════════════════════
TOPIC 3: Rest Assured — Responses, Assertions and Schema Validation
═══════════════════════════════════════════════════

## What Is It?
After Rest Assured sends a request, it returns a Response object containing everything the server sent back: status code, headers, cookies, and body. The assertion layer — built on Hamcrest matchers — lets you verify the response matches your expectations. Schema validation goes further by checking that the entire JSON structure conforms to a defined contract.

## Why Does It Exist? (The Problem It Solves)
Without structured assertions, a tester would manually print the response and eyeball it. Rest Assured + Hamcrest gives you machine-readable, self-documenting assertions that pass or fail automatically in your CI pipeline. Schema validation catches structural breaking changes — for example, a developer renames a field from "userId" to "user_id" — before it reaches production.

## Where Most People Get Confused
- .then() is declarative: you are describing what the response SHOULD look like, not writing if-statements.
- JsonPath syntax uses dot-notation for nested fields: "data.first_name" means the "first_name" key inside the "data" object.
- Array access uses bracket notation: "data[0].id" is the id of the first element in a "data" array.
- equalTo() is a Hamcrest matcher — it requires the static import of org.hamcrest.Matchers.*.
- Response time validation uses .time() in the .then() chain, NOT a separate method call.

## Mental Model / Analogy
Imagine you ordered a package online. The Hamcrest assertion layer is like your delivery checklist: "Is the box the right size? (statusCode check). Is the item inside the correct color? (body field check). Is the packaging intact (schema validation — structure is correct)?". Each check is independent and descriptive.

## Core Mechanics (How It Actually Works)
Two styles of asserting exist in Rest Assured:

Style 1 — Inline (chained, concise):
given().when().get("/users/2").then().statusCode(200).body("data.id", equalTo(2));

Style 2 — Extract to Response object (flexible, for reuse):
Response response = given().when().get("/users/2");
int statusCode = response.getStatusCode();
String email = response.jsonPath().getString("data.email");
List<String> names = response.jsonPath().getList("data.name");

JsonPath — reading the response body:
response.jsonPath().getString("name")           // single string field
response.jsonPath().getInt("data.id")           // integer field
response.jsonPath().getList("items")            // top-level array
response.jsonPath().getList("items.name")       // a specific field from each item in an array
response.jsonPath().getString("address.city")   // nested object field

Hamcrest Matchers — the most common ones:
equalTo(value)          // exact match
not(equalTo(value))     // negation
notNullValue()          // field exists and is not null
nullValue()             // field is null
hasSize(n)              // collection has exactly n elements
hasItem("value")        // collection contains this item
hasItems("a", "b")      // collection contains all these items
greaterThan(n)          // numeric comparison
lessThan(n)             // numeric comparison
containsString("text")  // string contains substring

Response Time Validation:
.then().time(lessThan(2000L))  // response came back in under 2 seconds (milliseconds)

Schema Validation (add dependency: rest-assured json-schema-validator):
.then().body(matchesJsonSchemaInClasspath("user-schema.json"))

## Syntax / API Reference

// Full assertion chain
given()
    .pathParam("id", 2)
.when()
    .get("/users/{id}")
.then()
    .statusCode(200)
    .header("Content-Type", containsString("application/json"))
    .body("data.id", equalTo(2))
    .body("data.email", notNullValue())
    .body("data.first_name", equalTo("Janet"))
    .time(lessThan(3000L));

// Extract Response for reuse in the same test
Response res = given().when().get("/users/2");
String firstName = res.jsonPath().getString("data.first_name");
System.out.println(firstName); // Janet

// Validate a JSON array
given().when().get("/users?page=2")
    .then()
    .body("data", hasSize(6))
    .body("data[0].id", equalTo(7))
    .body("data.first_name", hasItems("Michael", "Lindsay"));

## Real-World Implementation Example
Scenario: QA validates a user list endpoint — checking count, field presence, response time, and one specific user's data.

import io.restassured.RestAssured;
import io.restassured.response.Response;
import org.testng.Assert;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class ResponseAssertionTest {

    @BeforeClass
    public void setup() {
        RestAssured.baseURI = "https://reqres.in";
    }

    @Test
    public void validateUserListResponse() {
        given()
            .queryParam("page", 2)
        .when()
            .get("/api/users")
        .then()
            .statusCode(200)
            // Assert the response arrived quickly
            .time(lessThan(3000L))
            // Assert the "data" array has 6 users
            .body("data", hasSize(6))
            // Assert the first user's id is 7
            .body("data[0].id", equalTo(7))
            // Assert every user has a non-null email
            .body("data.email", everyItem(notNullValue()))
            // Assert a specific email exists somewhere in the list
            .body("data.email", hasItem("michael.lawson@reqres.in"));
    }

    @Test
    public void extractAndAssertManually() {
        // Extract response to run custom assertions with TestNG Assert
        Response response = given()
                                .pathParam("id", 1)
                            .when()
                                .get("/api/users/{id}");

        // Manual assertions using TestNG
        Assert.assertEquals(response.getStatusCode(), 200, "Status code mismatch");

        String email = response.jsonPath().getString("data.email");
        Assert.assertTrue(email.contains("@"), "Email format invalid: " + email);

        String contentType = response.getHeader("Content-Type");
        Assert.assertTrue(contentType.contains("application/json"), "Wrong content type");
    }
}

## Where Is This Used in Production?
Hamcrest matchers ship with JUnit and are used across Java testing ecosystems. The inline assertion style (chained .body()) is the standard in Rest Assured test suites at companies with microservice architectures. Schema validation is used in contract testing — ensuring the API consumer and producer agree on the shape of data.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using == instead of equalTo():
// WRONG: This will not compile or will always be true/false as a reference check
.body("data.id", == 2)

// RIGHT:
.body("data.id", equalTo(2))

Mistake 2 — Wrong JsonPath for nested arrays:
// WRONG: Trying to get a field that is inside an array
.body("items.name", equalTo("Widget")) // items is an array — this won't work as expected

// RIGHT: Use index for a specific item, or hasItem for any item
.body("items[0].name", equalTo("Widget"))
.body("items.name", hasItem("Widget"))

Mistake 3 — Not extracting response when you need the value in a later test step:
// WRONG: Trying to use the body value after the assertion chain ends
given().when().get("/api/users/1").then().statusCode(200);
String email = ???; // too late, response is gone

// RIGHT: Extract first
Response res = given().when().get("/api/users/1");
res.then().statusCode(200);
String email = res.jsonPath().getString("data.email"); // now reusable

## How This Connects to Other Topics
The Response extraction pattern is the foundation for chaining API calls — using the output of a POST (create) as the input for a subsequent GET or DELETE. Hamcrest matchers are also used in Selenium assertions when combined with TestNG. Schema validation connects to the Serialization/Deserialization topic where you define the POJO structure.

## Quick-Reference Cheat Sheet
| Task                          | Code                                           |
|-------------------------------|------------------------------------------------|
| Assert status code            | .then().statusCode(200)                        |
| Assert body field             | .body("field", equalTo("value"))               |
| Assert field not null         | .body("field", notNullValue())                 |
| Assert array size             | .body("list", hasSize(5))                      |
| Assert array contains item    | .body("list", hasItem("x"))                    |
| Assert response time          | .then().time(lessThan(2000L))                  |
| Assert header                 | .then().header("Content-Type", containsString("json")) |
| Extract string from body      | response.jsonPath().getString("data.email")    |
| Extract int from body         | response.jsonPath().getInt("data.id")          |
| Extract list from body        | response.jsonPath().getList("data")            |
| Validate JSON schema          | .body(matchesJsonSchemaInClasspath("s.json"))  |


═══════════════════════════════════════════════════
TOPIC 4: Serialization and Deserialization (POJOs with Rest Assured)
═══════════════════════════════════════════════════

## What Is It?
Serialization is converting a Java object (POJO) into a JSON string so it can be sent in an HTTP request body. Deserialization is the reverse — converting a JSON response body back into a Java object. POJO stands for Plain Old Java Object: a simple class with fields, a constructor, and getters/setters, with no framework dependencies.

## Why Does It Exist? (The Problem It Solves)
Without serialization, you write request bodies as raw string literals: "{\"name\": \"Anurag\", \"job\": \"QA\"}". For a large JSON payload with 20 fields, this becomes a maintenance nightmare — typos are invisible to the compiler, and renaming a field means hunting through string literals. With POJOs, your IDE catches typos, refactoring works automatically, and the code is self-documenting.

## Where Most People Get Confused
- A POJO is just a normal Java class. The magic is done by Jackson (or Gson) behind the scenes, not by the POJO itself.
- Rest Assured auto-detects Jackson on the classpath — you do not need to call ObjectMapper yourself in most cases.
- @JsonProperty("fieldName") maps a JSON key name to a differently-named Java field. Without it, the Java field name must exactly match the JSON key.
- @JsonIgnore tells Jackson to skip that field entirely during both serialization and deserialization.
- Deserializing into a List requires a TypeRef: response.as(new TypeRef<List<User>>(){})

## Mental Model / Analogy
Think of a POJO as a form template and Jackson as the translation service. When you want to fill out a form (send a request), Jackson translates your filled-in Java object into JSON text. When the server sends back JSON (a completed form), Jackson translates it back into a filled-in Java object. You work with typed Java objects; Jackson handles the text conversion.

## Core Mechanics (How It Actually Works)
Step 1: Add Jackson to pom.xml (Rest Assured can also work with Gson)
<dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
    <version>2.15.2</version>
</dependency>

Step 2: Create a POJO that matches your JSON structure.
Given this JSON:
{
  "name": "Anurag",
  "job": "QA Engineer"
}

Create this POJO:
public class UserRequest {
    private String name;
    private String job;

    // No-arg constructor required by Jackson for deserialization
    public UserRequest() {}

    public UserRequest(String name, String job) {
        this.name = name;
        this.job = job;
    }

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getJob() { return job; }
    public void setJob(String job) { this.job = job; }
}

Step 3: Use the POJO in Rest Assured
// Serialization — send POJO as request body
UserRequest userRequest = new UserRequest("Anurag", "QA Engineer");
given()
    .contentType("application/json")
    .body(userRequest)              // Jackson converts this to JSON automatically
.when()
    .post("/api/users");

// Deserialization — read response body into POJO
UserResponse userResponse = given()
    .pathParam("id", 2)
.when()
    .get("/api/users/{id}")
.then()
    .statusCode(200)
.extract()
    .as(UserResponse.class);       // Jackson converts JSON back to Java object

String email = userResponse.getData().getEmail(); // now strongly typed!

## Syntax / API Reference

// Jackson annotations
@JsonProperty("first_name")    // maps JSON key "first_name" to Java field "firstName"
private String firstName;

@JsonIgnore                    // exclude this field from JSON
private String internalId;

@JsonIgnoreProperties(ignoreUnknown = true)  // class-level: ignore extra JSON fields
public class UserResponse { ... }

// Nested POJO example for:
// { "data": { "id": 2, "email": "janet@reqres.in", "first_name": "Janet" } }

public class UserResponse {
    private UserData data;
    public UserData getData() { return data; }
    public void setData(UserData data) { this.data = data; }
}

public class UserData {
    private int id;
    private String email;
    @JsonProperty("first_name")
    private String firstName;
    // getters and setters...
}

## Real-World Implementation Example
Scenario: A QA engineer creates an Employee with an Address by building POJOs to match a nested JSON body, then sends a POST and deserializes the response.

// JSON to send:
// {
//   "name": "Anurag Pandey",
//   "department": "QA",
//   "address": {
//     "city": "Pune",
//     "pincode": "411001"
//   }
// }

// Step 1: Address POJO
public class Address {
    private String city;
    private String pincode;

    public Address() {}
    public Address(String city, String pincode) {
        this.city = city;
        this.pincode = pincode;
    }
    public String getCity() { return city; }
    public void setCity(String city) { this.city = city; }
    public String getPincode() { return pincode; }
    public void setPincode(String pincode) { this.pincode = pincode; }
}

// Step 2: Employee POJO
public class Employee {
    private String name;
    private String department;
    private Address address;

    public Employee() {}
    public Employee(String name, String department, Address address) {
        this.name = name;
        this.department = department;
        this.address = address;
    }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getDepartment() { return department; }
    public void setDepartment(String department) { this.department = department; }
    public Address getAddress() { return address; }
    public void setAddress(Address address) { this.address = address; }
}

// Step 3: Test using the POJOs
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class EmployeeApiTest {

    @Test
    public void createEmployeeWithAddress() {
        // Build the nested request object
        Address address = new Address("Pune", "411001");
        Employee employee = new Employee("Anurag Pandey", "QA", address);

        // Jackson serializes 'employee' to JSON automatically
        given()
            .contentType("application/json")
            .body(employee)
        .when()
            .post("/api/employees")
        .then()
            .statusCode(201)
            .body("name", equalTo("Anurag Pandey"))
            .body("address.city", equalTo("Pune"));
    }
}

## Where Is This Used in Production?
Every enterprise Java API testing framework uses this pattern. Rest Assured's integration with Jackson is so tight that it is listed as the recommended approach in the official Rest Assured documentation. Spring Boot applications use Jackson for their own JSON serialization — so the same POJOs used in application code can often be reused in tests.

## Common Mistakes & How to Avoid Them

Mistake 1 — Missing no-arg constructor (deserialization fails):
// WRONG: Jackson cannot create the object during deserialization
public class User {
    private String name;
    public User(String name) { this.name = name; } // only parameterized constructor
}

// RIGHT: Always add a no-arg constructor
public class User {
    private String name;
    public User() {}                               // required by Jackson
    public User(String name) { this.name = name; }
}

Mistake 2 — JSON key mismatch without @JsonProperty:
// JSON: { "first_name": "Janet" }
// WRONG: Java field named differently without annotation
private String firstName; // Jackson looks for "firstName" in JSON, finds nothing → null

// RIGHT: Use @JsonProperty to bridge the naming gap
@JsonProperty("first_name")
private String firstName; // now correctly mapped

Mistake 3 — Not using @JsonIgnoreProperties for extra fields:
// WRONG: Response has 10 fields but POJO only has 3 → UnrecognizedPropertyException
public class UserResponse { private int id; private String name; }

// RIGHT: Tell Jackson to ignore fields you do not need
@JsonIgnoreProperties(ignoreUnknown = true)
public class UserResponse { private int id; private String name; }

## How This Connects to Other Topics
Serialization is the "send" side of API testing — it connects to the Builder pattern (often used to construct complex POJOs). Deserialization connects to JsonPath — both are ways to access response data, but deserialization gives you type safety and IDE support. The POJO structure here is the same foundation used in the API Framework Design topic.

## Quick-Reference Cheat Sheet
| Task                            | Code                                           |
|---------------------------------|------------------------------------------------|
| Send POJO as body               | .contentType("application/json").body(myPojo)  |
| Deserialize response to POJO    | .extract().as(MyClass.class)                   |
| Deserialize to list of POJOs    | .extract().as(new TypeRef<List<MyClass>>(){})  |
| Map JSON key to Java field      | @JsonProperty("json_key")                      |
| Skip unknown fields             | @JsonIgnoreProperties(ignoreUnknown = true)    |
| Exclude field from JSON         | @JsonIgnore                                    |


═══════════════════════════════════════════════════
TOPIC 5: Authentication & Authorization in API Testing
═══════════════════════════════════════════════════

## What Is It?
Authentication answers "who are you?" — proving identity. Authorization answers "what are you allowed to do?" — checking permissions. In API testing, this means sending the right credentials or tokens with your requests so the server accepts them, and then verifying that different credential types get the right access or rejection responses.

## Why Does It Exist? (The Problem It Solves)
Without authentication testing, a QA might only test the happy path with admin credentials. The real bugs live in the edges: does an expired token return 401? Does a non-admin user correctly get 403 when trying to delete another user's account? Auth is the most critical security layer to test.

## Where Most People Get Confused
- Authentication (AuthN) and Authorization (AuthZ) are NOT the same. 401 = AuthN failed. 403 = AuthZ failed.
- Basic Auth is not the same as sending a username/password in the body. Basic Auth encodes them in the Authorization header as Base64.
- Bearer token and JWT are related but not identical: a JWT is a specific format of token; a bearer token is any token placed in the Authorization header. Most modern APIs use JWT as the bearer token.
- OAuth 2.0 is a framework for obtaining tokens, not a way of sending them. Once you have the OAuth token, you still send it as a Bearer token in the header.
- API keys can appear in a header OR a query parameter — the API documentation will specify which.

## Mental Model / Analogy
Authentication is showing your ID at the door (you are who you claim to be). Authorization is the bouncer checking your wristband after you are inside (you have the right permissions for this area). Basic Auth is like showing a laminated ID card. Bearer tokens are like a wristband you got after showing ID — faster to check, no need to verify credentials every time. OAuth is the process of going to the ID desk, getting verified, and receiving that wristband.

## Core Mechanics (How It Actually Works)

1. No Auth: No Authorization header. Only works for public endpoints.

2. Basic Auth: Username and password encoded as Base64 and sent in the header.
   Header format: Authorization: Basic dXNlcm5hbWU6cGFzc3dvcmQ=
   Rest Assured has built-in support: .auth().basic("username", "password")

3. Bearer Token / JWT: A token string sent in the header.
   Header format: Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
   Obtain the token first (usually via a login POST), then inject it into subsequent requests.

4. Digest Auth: A challenge-response mechanism — the server sends a nonce, the client hashes credentials + nonce. More secure than Basic. Less common now.
   Rest Assured: .auth().digest("username", "password")

5. API Key: A static key passed either in a header or query param.
   In header: .header("x-api-key", "your-key")
   In query: .queryParam("api_key", "your-key")

6. OAuth 2.0: A multi-step flow (client sends client_id/secret to auth server, gets access_token, uses it as Bearer token). In testing, you typically call the token endpoint first, extract the token, then use it.

## Syntax / API Reference

// Basic Auth
given()
    .auth().basic("admin", "password123")
.when()
    .get("/api/admin/dashboard");

// Bearer Token — inject manually
String token = "eyJhbGciOiJIUzI1NiIs..."; // obtained from login response
given()
    .header("Authorization", "Bearer " + token)
.when()
    .get("/api/profile");

// API Key in header
given()
    .header("x-api-key", "abc123secretkey")
.when()
    .get("/api/data");

// API Key as query parameter
given()
    .queryParam("apiKey", "abc123secretkey")
.when()
    .get("/api/data");

// OAuth 2.0 — get token first, then use it
@Test
public void testWithOAuthToken() {
    // Step 1: Get token from auth server
    String accessToken = given()
        .contentType("application/x-www-form-urlencoded")
        .formParam("grant_type", "client_credentials")
        .formParam("client_id", "myClientId")
        .formParam("client_secret", "myClientSecret")
    .when()
        .post("https://auth.example.com/token")
    .then()
        .statusCode(200)
    .extract()
        .jsonPath().getString("access_token"); // extract the token string

    // Step 2: Use extracted token in the actual API call
    given()
        .header("Authorization", "Bearer " + accessToken)
    .when()
        .get("https://api.example.com/protected/data")
    .then()
        .statusCode(200);
}

## Real-World Implementation Example
Scenario: A QA tests three security scenarios: a public endpoint (no auth), a protected endpoint with a valid token, and a rejected request with an expired/wrong token.

import io.restassured.RestAssured;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Test;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class AuthTest {

    private String validToken;

    @BeforeClass
    public void setup() {
        RestAssured.baseURI = "https://reqres.in";
    }

    @Test(priority = 1)
    public void testPublicEndpoint() {
        // No auth needed — public endpoint
        given()
        .when()
            .get("/api/users?page=1")
        .then()
            .statusCode(200);
    }

    @Test(priority = 2)
    public void loginAndExtractToken() {
        // Step 1: Login to get a token
        validToken = given()
            .contentType("application/json")
            .body("{\"email\": \"eve.holt@reqres.in\", \"password\": \"cityslicka\"}")
        .when()
            .post("/api/login")
        .then()
            .statusCode(200)
        .extract()
            .jsonPath().getString("token"); // "QpwL5tpe83ilfN2"
    }

    @Test(priority = 3, dependsOnMethods = "loginAndExtractToken")
    public void testProtectedEndpointWithValidToken() {
        given()
            .header("Authorization", "Bearer " + validToken) // inject extracted token
        .when()
            .get("/api/users/2")
        .then()
            .statusCode(200)
            .body("data.id", equalTo(2));
    }

    @Test
    public void testWithInvalidToken_ShouldReturn401() {
        given()
            .header("Authorization", "Bearer INVALID_TOKEN_XYZ")
        .when()
            .get("/api/users/2")
        .then()
            .statusCode(401); // Assert server rejects the bad token
    }
}

## Where Is This Used in Production?
Every production API has authentication. In QA automation frameworks, the login step is typically extracted into a utility class or a @BeforeSuite method so the token is obtained once and reused across all tests. JWT tokens have an expiry — production-grade frameworks include token refresh logic. API key testing is common when testing third-party integrations (payment gateways, SMS providers).

## Common Mistakes & How to Avoid Them

Mistake 1 — Not testing the 401/403 negative paths:
// WRONG: Only testing happy path (valid credentials)
// This leaves the security gate untested

// RIGHT: Always include a test with no auth or wrong credentials
given()
    .when().get("/api/admin/data")
    .then().statusCode(401); // verify unprotected access is rejected

Mistake 2 — Hardcoding tokens in test code:
// WRONG: Token in source code — security risk, breaks when token expires
.header("Authorization", "Bearer eyJhbGc...abc123hardcoded")

// RIGHT: Extract token dynamically from login response in @BeforeClass
String token = loginAndGetToken(); // a helper method that calls the login endpoint

Mistake 3 — Confusing 401 and 403 in test assertions:
// A wrong token → 401 (authentication failed)
// A valid token with wrong role/scope → 403 (authorization failed)
// These need different test scenarios and different assertions

## How This Connects to Other Topics
The token extraction pattern (login → extract → inject) is the foundation of request chaining covered in the Real-World Scenarios topic. The Authorization header is typically configured in RequestSpecification so you do not repeat it in every test. OAuth token handling connects to Environment & Configuration Management (storing client credentials per environment).

## Quick-Reference Cheat Sheet
| Auth Type     | How to Send                               | Rest Assured Code                             |
|---------------|-------------------------------------------|-----------------------------------------------|
| None          | No header                                 | (nothing)                                     |
| Basic Auth    | Authorization: Basic Base64(user:pass)    | .auth().basic("user", "pass")                 |
| Bearer Token  | Authorization: Bearer <token>             | .header("Authorization", "Bearer " + token)   |
| API Key (hdr) | x-api-key: <key>                          | .header("x-api-key", "yourKey")               |
| API Key (qp)  | ?api_key=<key>                            | .queryParam("api_key", "yourKey")             |
| OAuth 2.0     | POST to token endpoint → use Bearer       | Extract token first, then use Bearer header   |
| Digest Auth   | Challenge-response in Authorization hdr   | .auth().digest("user", "pass")                |

| Status | Meaning for Auth            |
|--------|-----------------------------|
| 200    | Authenticated + Authorized  |
| 401    | Not authenticated (bad/no token) |
| 403    | Authenticated but no permission |
