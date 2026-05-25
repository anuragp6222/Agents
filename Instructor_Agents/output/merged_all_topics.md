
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

═══════════════════════════════════════════════════
TOPIC 26: TestNG — Annotations, Execution Order and testng.xml
═══════════════════════════════════════════════════

## What Is It?
TestNG (Test Next Generation) is a Java testing framework that controls how your tests are organized, configured, and run. Annotations are markers you place above methods to tell TestNG what role each method plays — is it a test? a setup step? a teardown step? The testng.xml file is the project-level configuration file that defines which tests run, in what order, and with what settings.

## Why Does It Exist? (The Problem It Solves)
Without a framework, you would have to manually run each test method, manually set up databases or browser sessions before each test, and manually clean up afterward. TestNG's annotations automate the lifecycle — every test gets a clean, configured environment with zero extra code in the test method itself. testng.xml lets you group tests into suites and run specific subsets without changing your Java code.

## Where Most People Get Confused
- @BeforeClass runs once before all tests IN THAT CLASS. @BeforeMethod runs before EACH individual test method. Mixing these up causes tests to share state when they should not, or wastes time repeating expensive setup unnecessarily.
- @BeforeTest and @AfterTest are scoped to the <test> tag inside testng.xml, NOT to a single test method. This confuses most beginners because the word "test" means something different in TestNG than it does in everyday speech.
- The execution order is: @BeforeSuite → @BeforeTest → @BeforeClass → @BeforeMethod → @Test → @AfterMethod → @AfterClass → @AfterTest → @AfterSuite.
- priority attribute in @Test: lower numbers run first. Default priority is 0. Tests with the same priority run in alphabetical order.
- dependsOnMethods in @Test: if the method it depends on fails, the dependent test is SKIPPED, not failed. This is an important distinction for reporting.
- enabled=false on @Test skips that test. It still appears in the report as "skipped."

## Mental Model / Analogy
Think of a TestNG test class as a school exam day. @BeforeSuite = the school opens and exam rooms are unlocked (once per the whole day). @BeforeTest = each exam room is prepared for its set of students (once per test group). @BeforeClass = the invigilator distributes blank answer papers to the specific exam (once per class). @BeforeMethod = each student's question paper is placed face-down before each question session (before each @Test). @Test = the student answers the question. @AfterMethod = the invigilator collects that answer paper. @AfterClass = the room is cleared. @AfterSuite = the school is locked up.

## Core Mechanics (How It Actually Works)

Lifecycle annotations and their scope:
- @BeforeSuite / @AfterSuite     — runs once per entire test suite (all classes, all tests)
- @BeforeTest / @AfterTest       — runs once per <test> tag in testng.xml
- @BeforeClass / @AfterClass     — runs once per test class
- @BeforeMethod / @AfterMethod   — runs before/after every single @Test method
- @BeforeGroups / @AfterGroups   — runs before/after the first/last test in a named group

Execution order demonstration:

import org.testng.annotations.*;

public class LifecycleDemo {

    @BeforeSuite
    public void beforeSuite() {
        System.out.println("1. beforeSuite — runs once for the whole run");
    }

    @BeforeClass
    public void beforeClass() {
        System.out.println("2. beforeClass — runs once before all tests in this class");
    }

    @BeforeMethod
    public void beforeMethod() {
        System.out.println("3. beforeMethod — runs before EACH test");
    }

    @Test(priority = 1)
    public void testLogin() {
        System.out.println("4. testLogin");
    }

    @Test(priority = 2)
    public void testDashboard() {
        System.out.println("4. testDashboard — priority 2, runs after priority 1");
    }

    @Test(enabled = false)
    public void skippedTest() {
        System.out.println("This never runs");
    }

    @AfterMethod
    public void afterMethod() {
        System.out.println("5. afterMethod — runs after EACH test");
    }

    @AfterClass
    public void afterClass() {
        System.out.println("6. afterClass — runs once after all tests in this class");
    }

    @AfterSuite
    public void afterSuite() {
        System.out.println("7. afterSuite — runs once at the very end");
    }
}

// Output order:
// 1. beforeSuite
// 2. beforeClass
// 3. beforeMethod → 4. testLogin → 5. afterMethod
// 3. beforeMethod → 4. testDashboard → 5. afterMethod
// 6. afterClass
// 7. afterSuite

testng.xml — the suite configuration file:

<!DOCTYPE suite SYSTEM "https://testng.org/testng-1.0.dtd">
<suite name="MyTestSuite" verbose="1">

    <!-- Pass parameters here — readable in @Test via @Parameters -->
    <parameter name="browser" value="chrome"/>
    <parameter name="env" value="QA"/>

    <test name="API Tests">
        <classes>
            <class name="com.example.tests.UserApiTest"/>
            <class name="com.example.tests.OrderApiTest"/>
        </classes>
    </test>

    <test name="Smoke Tests">
        <groups>
            <run>
                <include name="smoke"/>   <!-- only run @Test(groups = "smoke") -->
            </run>
        </groups>
        <classes>
            <class name="com.example.tests.LoginTest"/>
        </classes>
    </test>

</suite>

Reading testng.xml parameters in a test:

import org.testng.annotations.Parameters;
import org.testng.annotations.Test;

public class ConfigurableTest {

    @Parameters({"browser", "env"})
    @BeforeClass
    public void setup(String browser, String env) {
        // browser = "chrome", env = "QA" (from testng.xml)
        System.out.println("Running on: " + browser + " against: " + env);
    }

    @Test(groups = {"smoke", "regression"})
    public void loginTest() {
        // This test is tagged as both "smoke" and "regression"
    }

    @Test(dependsOnMethods = "loginTest")
    public void dashboardTest() {
        // Only runs if loginTest PASSED
        // If loginTest fails or is skipped → this test is SKIPPED
    }
}

## Real-World Implementation Example
Scenario: A QA builds a BaseTest class that every test class inherits, handling driver/spec setup and teardown via lifecycle annotations.

import io.restassured.RestAssured;
import io.restassured.builder.RequestSpecBuilder;
import io.restassured.specification.RequestSpecification;
import org.testng.annotations.*;

public class BaseTest {

    protected RequestSpecification requestSpec;

    @BeforeSuite
    public void globalSetup() {
        // Runs once — set global RestAssured logging
        RestAssured.enableLoggingOfRequestAndResponseIfValidationFails();
        System.out.println("[SUITE] Global setup complete");
    }

    @BeforeClass
    public void classSetup() {
        // Runs once per test class — build the reusable request spec
        requestSpec = new RequestSpecBuilder()
            .setBaseUri("https://reqres.in")
            .setBasePath("/api")
            .setContentType("application/json")
            .build();
        System.out.println("[CLASS] Spec initialized for: " + getClass().getSimpleName());
    }

    @AfterSuite
    public void globalTeardown() {
        System.out.println("[SUITE] All tests complete");
    }
}

// Test class extends BaseTest to inherit all setup
public class UserApiTest extends BaseTest {

    @Test(priority = 1, groups = "smoke")
    public void getUser_ShouldReturn200() {
        // requestSpec is already set up by @BeforeClass in BaseTest
        io.restassured.RestAssured
            .given(requestSpec)
            .pathParam("id", 2)
            .when()
            .get("/users/{id}")
            .then()
            .statusCode(200);
    }

    @Test(priority = 2, dependsOnMethods = "getUser_ShouldReturn200")
    public void createUser_ShouldReturn201() {
        io.restassured.RestAssured
            .given(requestSpec)
            .body("{\"name\":\"Anurag\",\"job\":\"QA\"}")
            .when()
            .post("/users")
            .then()
            .statusCode(201);
    }
}

## Where Is This Used in Production?
Every Java test automation project at scale uses TestNG. The BaseTest + lifecycle annotation pattern is universal in Selenium and Rest Assured frameworks at companies with more than one test class. testng.xml is the entry point for CI/CD pipelines — Jenkins or GitHub Actions calls `mvn test -DsuiteXmlFile=testng.xml` to run the configured suite.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using @BeforeClass when @BeforeMethod is needed (shared mutable state):
// WRONG: WebDriver created once in @BeforeClass — all tests share one browser window
@BeforeClass
public void setupDriver() { driver = new ChromeDriver(); } // one shared driver

// RIGHT: Create a fresh driver before EACH test — tests are isolated
@BeforeMethod
public void setupDriver() { driver = new ChromeDriver(); }
@AfterMethod
public void teardownDriver() { driver.quit(); }

Mistake 2 — Forgetting that dependsOnMethods causes SKIP, not FAIL:
// If "loginTest" fails, "checkoutTest" will show as SKIPPED in the report
// This is correct behavior but confuses teams expecting a FAIL
// Always check the test that the dependency points to first

Mistake 3 — Using priority to imply data dependencies:
// WRONG: priority only controls order, it does NOT pass data between tests
@Test(priority = 1)
public void createUser() { userId = response.jsonPath().getInt("id"); }

@Test(priority = 2)
public void getUser() {
    // userId may or may not have been set — no guarantee across test instances
}
// RIGHT: Chain tests using dependsOnMethods AND use instance variables carefully,
// or better yet, call the API inside the dependent test itself.

## How This Connects to Other Topics
The @BeforeClass and @BeforeMethod lifecycle hooks are where you initialize RequestSpecification and WebDriver — those topics connect directly here. TestNG annotations are the skeleton around which DataProvider, Listeners, and Parallel execution (next two topics) are built. testng.xml is also where you configure parallel execution thread count and suite-level parameters.

## Quick-Reference Cheat Sheet
| Annotation       | Scope                  | Runs                                        |
|------------------|------------------------|---------------------------------------------|
| @BeforeSuite     | Entire suite           | Once, before all tests in the run           |
| @BeforeTest      | <test> tag in xml      | Once per <test> block                       |
| @BeforeClass     | One test class         | Once before first @Test in class            |
| @BeforeMethod    | One test method        | Before every single @Test                   |
| @Test            | The actual test        | When triggered by TestNG                    |
| @AfterMethod     | One test method        | After every single @Test                    |
| @AfterClass      | One test class         | Once after last @Test in class              |
| @AfterTest       | <test> tag in xml      | Once per <test> block                       |
| @AfterSuite      | Entire suite           | Once, after all tests in the run            |

| @Test Attribute       | Purpose                                           |
|-----------------------|---------------------------------------------------|
| priority              | Lower number runs first; default 0                |
| enabled = false       | Skips the test; shows as SKIPPED in report        |
| groups                | Tag test for selective inclusion/exclusion        |
| dependsOnMethods      | Skip this test if named method did not PASS       |
| description           | Human-readable description in reports             |
| timeOut               | Fail test if it takes longer than N milliseconds  |


═══════════════════════════════════════════════════
TOPIC 27: TestNG — Listeners, Retry and Screenshot on Failure
═══════════════════════════════════════════════════

## What Is It?
A TestNG Listener is a class that "listens" to test execution events — test started, test passed, test failed, test skipped — and lets you run custom code when those events fire. The most common listeners are ITestListener (react to individual test outcomes), IReporter (generate custom reports after the suite finishes), IRetryAnalyzer (automatically re-run a failed test up to N times), and IAnnotationTransformer (modify annotations programmatically at runtime).

## Why Does It Exist? (The Problem It Solves)
Without listeners, you would need to add try-catch and screenshot logic inside every single test method. With ITestListener, you write that logic once — the listener fires on every failure automatically. Without IRetryAnalyzer, a single flaky network hiccup causes a test failure that engineers must investigate. Retry logic gives the test a second chance before calling it a real failure.

## Where Most People Get Confused
- ITestListener vs IReporter: ITestListener fires during the run (real-time). IReporter fires after the entire suite completes. Use ITestListener for screenshots; use IReporter for building a custom HTML/Excel report at the end.
- Registering a listener: three ways exist — via testng.xml (cleanest), via @Listeners annotation on the class, or via ServiceLoader. Most teams use testng.xml so listener registration is centralized.
- IRetryAnalyzer must be linked to the @Test annotation. You can do this manually with @Test(retryAnalyzer = MyRetry.class) or use IAnnotationTransformer to apply it globally without touching every @Test annotation.
- The retry mechanism runs the whole test method again — it does NOT retry individual assertions. If a test has 10 assertions and the 8th fails, the entire test reruns from the beginning.
- Taking a screenshot inside onTestFailure requires access to the WebDriver instance. The cleanest way is to store the driver in a ThreadLocal variable (covered in the framework design topic) so the listener can retrieve it safely.

## Mental Model / Analogy
A listener is a smoke alarm. You install it once in the building (register it). It monitors continuously without you having to do anything. When a fire (test failure) is detected, it automatically triggers the siren (screenshots, alerts, logs). You did not have to put a smoke alarm in every single room (method) — one alarm covers the whole floor.

## Core Mechanics (How It Actually Works)

ITestListener — react to test events:

import org.testng.*;

public class TestExecutionListener implements ITestListener {

    @Override
    public void onTestStart(ITestResult result) {
        System.out.println("[START] " + result.getName());
    }

    @Override
    public void onTestSuccess(ITestResult result) {
        System.out.println("[PASS]  " + result.getName());
    }

    @Override
    public void onTestFailure(ITestResult result) {
        System.out.println("[FAIL]  " + result.getName());
        System.out.println("  Cause: " + result.getThrowable().getMessage());
        // Screenshot logic would go here (see Real-World Example)
    }

    @Override
    public void onTestSkipped(ITestResult result) {
        System.out.println("[SKIP]  " + result.getName() + " — dependency failed");
    }

    // onStart, onFinish, onTestFailedButWithinSuccessPercentage also available
}

Register in testng.xml:
<suite name="MySuite">
    <listeners>
        <listener class-name="com.example.listeners.TestExecutionListener"/>
        <listener class-name="com.example.listeners.RetryListener"/>
    </listeners>
    <test name="API Tests">
        <classes>
            <class name="com.example.tests.UserApiTest"/>
        </classes>
    </test>
</suite>

IRetryAnalyzer — retry failed tests up to N times:

import org.testng.IRetryAnalyzer;
import org.testng.ITestResult;

public class RetryAnalyzer implements IRetryAnalyzer {

    private int retryCount = 0;
    private static final int MAX_RETRY = 2; // retry up to 2 times (3 attempts total)

    @Override
    public boolean retry(ITestResult result) {
        if (retryCount < MAX_RETRY) {
            retryCount++;
            System.out.println("[RETRY] Attempt " + retryCount + " for: " + result.getName());
            return true;  // true = retry; false = stop retrying
        }
        return false;
    }
}

Apply retry to a specific test:

@Test(retryAnalyzer = RetryAnalyzer.class)
public void flakyNetworkTest() {
    // This test will be retried up to 2 times if it fails
}

IAnnotationTransformer — apply retry globally without modifying every @Test:

import org.testng.IAnnotationTransformer;
import org.testng.annotations.ITestAnnotation;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;

public class RetryListener implements IAnnotationTransformer {

    @Override
    public void transform(ITestAnnotation annotation,
                          Class testClass,
                          Constructor testConstructor,
                          Method testMethod) {
        // Add RetryAnalyzer to every @Test in the suite automatically
        annotation.setRetryAnalyzer(RetryAnalyzer.class);
    }
}
// Register RetryListener in testng.xml → all tests get retry for free

## Real-World Implementation Example
Scenario: A QA framework takes a screenshot whenever any test fails and attaches the path to the TestNG report. A retry analyzer handles flaky API timeouts.

import org.testng.*;
import java.io.File;
import java.text.SimpleDateFormat;
import java.util.Date;

// Assumes WebDriver is stored in a ThreadLocal in a DriverManager utility class
public class ScreenshotListener implements ITestListener {

    @Override
    public void onTestFailure(ITestResult result) {
        System.out.println("[SCREENSHOT] Capturing failure for: " + result.getName());

        // In a Selenium framework, retrieve driver from ThreadLocal:
        // WebDriver driver = DriverManager.getDriver();
        // TakesScreenshot ts = (TakesScreenshot) driver;
        // File src = ts.getScreenshotAs(OutputType.FILE);

        // For this example, we simulate the path:
        String timestamp = new SimpleDateFormat("yyyyMMdd_HHmmss").format(new Date());
        String screenshotPath = "screenshots/" + result.getName() + "_" + timestamp + ".png";

        // Attach to TestNG report
        Reporter.log("<br><b>Screenshot:</b> <a href='" + screenshotPath
            + "'>" + screenshotPath + "</a>", true);

        System.out.println("[SCREENSHOT] Saved: " + screenshotPath);
    }

    @Override
    public void onTestStart(ITestResult result) {
        System.out.println("[START] Test: " + result.getName()
            + " | Class: " + result.getTestClass().getName());
    }

    @Override
    public void onTestSuccess(ITestResult result) {
        System.out.println("[PASS] " + result.getName()
            + " (" + (result.getEndMillis() - result.getStartMillis()) + "ms)");
    }

    @Override
    public void onTestSkipped(ITestResult result) {
        System.out.println("[SKIP] " + result.getName());
    }
}

// Retry analyzer for flaky API tests
public class ApiRetryAnalyzer implements IRetryAnalyzer {

    private int count = 0;
    private static final int MAX = 2;

    @Override
    public boolean retry(ITestResult result) {
        if (count < MAX) {
            count++;
            System.out.println("[RETRY " + count + "/" + MAX + "] " + result.getName());
            return true;
        }
        return false;
    }
}

## Where Is This Used in Production?
ITestListener is the standard way to capture screenshots in Selenium frameworks at every company with a sizeable QA team. Allure and Extent Reports both work as ITestListener/IReporter implementations. IRetryAnalyzer is used in API test suites where network flakiness occasionally causes legitimate tests to fail. IAnnotationTransformer is used in large suites where adding retryAnalyzer to every @Test annotation is not practical.

## Common Mistakes & How to Avoid Them

Mistake 1 — Registering the listener via @Listeners on each class instead of once in testng.xml:
// WRONG: Same listener registered on every class — causes duplicate execution
@Listeners(ScreenshotListener.class)
public class LoginTest { ... }

@Listeners(ScreenshotListener.class)
public class DashboardTest { ... }

// RIGHT: Register once in testng.xml — applies to the entire suite automatically
// <listeners><listener class-name="...ScreenshotListener"/></listeners>

Mistake 2 — Relying on retry to hide real bugs:
// WRONG: Setting MAX_RETRY = 5 and assuming all failures are "flaky"
// Retry is for INFRASTRUCTURE flakiness (network, timing) only
// A real bug will fail all 5 attempts and waste time

// RIGHT: Keep MAX_RETRY at 1 or 2 max; investigate any test that consistently needs retry

Mistake 3 — Not resetting retryCount between test runs:
// WRONG: retryCount is an instance variable — but TestNG may reuse the analyzer instance
// In parallel execution this causes unexpected behavior

// RIGHT: Store retryCount in a ThreadLocal if running tests in parallel
private ThreadLocal<Integer> retryCount = ThreadLocal.withInitial(() -> 0);

## How This Connects to Other Topics
IRetryAnalyzer connects directly to the TestNG DataProvider topic — when tests are data-driven, each data row is a separate invocation and can be individually retried. ITestListener connects to the API Framework Design and CI/CD topic — in a CI pipeline, listener output feeds into the build report. The screenshot mechanism in ITestListener is a fundamental building block of every Selenium Page Object framework.

## Quick-Reference Cheat Sheet
| Interface              | When It Fires                   | Common Use                          |
|------------------------|---------------------------------|-------------------------------------|
| ITestListener          | During test execution           | Screenshots, console logging        |
| IReporter              | After entire suite completes    | Custom HTML/Excel report            |
| IRetryAnalyzer         | After each test failure         | Retry flaky tests N times           |
| IAnnotationTransformer | Before tests start (annotation) | Apply retry globally, modify groups |

| ITestListener Method   | When Called                                  |
|------------------------|----------------------------------------------|
| onTestStart            | Before test method body runs                 |
| onTestSuccess          | After @Test passes                           |
| onTestFailure          | After @Test throws AssertionError/Exception  |
| onTestSkipped          | When test is skipped (dependency failed)     |
| onStart                | Before first test in the test class          |
| onFinish               | After last test in the test class            |


═══════════════════════════════════════════════════
TOPIC 28: TestNG — DataProvider and Parallel Execution
═══════════════════════════════════════════════════

## What Is It?
@DataProvider is a TestNG feature that lets one test method run multiple times with different input data — each row of data is an independent invocation with its own pass/fail result. Parallel execution tells TestNG to run multiple tests, classes, or methods simultaneously using threads, dramatically cutting total run time.

## Why Does It Exist? (The Problem It Solves)
Without DataProvider, testing the same logic with 10 different inputs means writing 10 duplicate test methods. That is 10x the code to maintain. DataProvider separates the test logic from the test data — change the data without touching the test code. Without parallel execution, 100 API tests that each take 2 seconds run in 200 seconds sequentially. Parallel execution with 5 threads cuts that to 40 seconds.

## Where Most People Get Confused
- @DataProvider returns Object[][] — a 2D array. The outer array is the list of test invocations; the inner array is the parameters for that one invocation. So Object[][] with 5 rows means 5 test runs.
- The @Test method's parameters must match the column types and count in the Object[][] exactly. A mismatch causes a runtime error, not a compile error.
- @DataProvider can live in a separate class (useful for sharing data across test classes). Reference it with @Test(dataProvider = "users", dataProviderClass = TestData.class).
- Parallel DataProvider: adding parallel = true to @DataProvider runs all invocations simultaneously — useful for load testing an API with multiple payloads at once, but requires thread-safe test code.
- Parallel execution levels in testng.xml: "methods" (each test method in its own thread), "classes" (each class in its own thread), "tests" (each <test> block in its own thread), "instances" (each object instance in its own thread).
- Thread count controls the maximum number of concurrent threads. Setting it too high can overload the test environment or the API under test.

## Mental Model / Analogy
@DataProvider is like a table at a restaurant. The table has rows — each row is one order. The same chef (test method) prepares each order using the row's specific ingredients (parameters). The chef's recipe (test logic) never changes; only the ingredients change per row.
Parallel execution is like hiring multiple chefs. Instead of one chef cooking every order sequentially, five chefs cook simultaneously — the total time drops by a factor of five, assuming enough oven space (enough server capacity).

## Core Mechanics (How It Actually Works)

Basic @DataProvider example:

import org.testng.annotations.DataProvider;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class DataDrivenTest {

    // @DataProvider method — returns Object[][]
    // Each inner array = one test invocation's parameters
    @DataProvider(name = "userData")
    public Object[][] getUserData() {
        return new Object[][] {
            { "eve.holt@reqres.in",   "cityslicka", 200 }, // valid credentials → 200
            { "invalid@reqres.in",    "wrongpass",  400 }, // invalid → 400
            { "",                     "cityslicka", 400 }, // missing email → 400
        };
    }

    // @Test consumes the data — method params match columns in Object[][]
    @Test(dataProvider = "userData")
    public void testLogin(String email, String password, int expectedStatus) {
        given()
            .baseUri("https://reqres.in")
            .contentType("application/json")
            .body("{\"email\":\"" + email + "\",\"password\":\"" + password + "\"}")
        .when()
            .post("/api/login")
        .then()
            .statusCode(expectedStatus); // different expected status per row
    }
}

// TestNG runs testLogin 3 times — once per data row
// Report shows 3 separate test results

@DataProvider in a separate class (shared across test classes):

// TestData.java — shared data provider class
public class TestData {

    @DataProvider(name = "userIds")
    public static Object[][] userIds() {
        return new Object[][] {
            { 1 },
            { 2 },
            { 3 },
        };
    }
}

// Reference from another test class
import org.testng.annotations.Test;

public class UserTest {

    @Test(dataProvider = "userIds", dataProviderClass = TestData.class)
    public void getEachUser(int id) {
        given()
            .baseUri("https://reqres.in")
            .pathParam("id", id)
        .when()
            .get("/api/users/{id}")
        .then()
            .statusCode(200)
            .body("data.id", equalTo(id));
    }
}

Parallel DataProvider execution:

@DataProvider(name = "parallelData", parallel = true)
public Object[][] parallelData() {
    return new Object[][] {
        { "payload1" }, { "payload2" }, { "payload3" },
        { "payload4" }, { "payload5" }
    };
}
// All 5 rows execute simultaneously — test must be thread-safe

Parallel execution in testng.xml:

<suite name="ParallelSuite" parallel="methods" thread-count="4">
    <test name="API Tests">
        <classes>
            <class name="com.example.tests.UserApiTest"/>
            <class name="com.example.tests.OrderApiTest"/>
        </classes>
    </test>
</suite>

// parallel="methods" → each @Test method runs in its own thread (up to 4 simultaneously)
// parallel="classes" → each class runs in its own thread
// parallel="tests"   → each <test> tag runs in its own thread
// thread-count       → max concurrent threads

## Real-World Implementation Example
Scenario: A QA runs a CRUD test for multiple user IDs in parallel using a DataProvider, and the test verifies both the status code and a key response field for each user.

import io.restassured.RestAssured;
import io.restassured.response.Response;
import org.testng.Assert;
import org.testng.annotations.*;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class ParallelApiTest {

    @BeforeClass
    public void setup() {
        RestAssured.baseURI = "https://reqres.in";
    }

    // DataProvider — 4 rows = 4 independent test runs
    @DataProvider(name = "userDataSet", parallel = true)
    public Object[][] userDataSet() {
        return new Object[][] {
            { 1, "george.bluth@reqres.in"  },
            { 2, "janet.weaver@reqres.in"  },
            { 3, "emma.wong@reqres.in"     },
            { 4, "eve.holt@reqres.in"      }
        };
    }

    @Test(dataProvider = "userDataSet")
    public void verifyUserEmail(int userId, String expectedEmail) {
        // Each row runs independently — thread-safe because RestAssured uses local variables
        Response response = given()
            .pathParam("id", userId)
        .when()
            .get("/api/users/{id}");

        // Assert status
        Assert.assertEquals(response.getStatusCode(), 200,
            "Unexpected status for user " + userId);

        // Assert email matches expected value for that user
        String actualEmail = response.jsonPath().getString("data.email");
        Assert.assertEquals(actualEmail, expectedEmail,
            "Email mismatch for user ID " + userId);

        System.out.println("[Thread " + Thread.currentThread().getId()
            + "] userId=" + userId + " PASSED");
    }
}

## Where Is This Used in Production?
DataProvider is the standard approach for data-driven API testing in Java — CSV files, Excel sheets, or database queries feed into the DataProvider method which returns Object[][]. Parallel execution at the "methods" level is common in REST API test suites because API tests are stateless and naturally thread-safe. CI/CD pipelines set thread-count via Maven Surefire plugin properties to balance speed with server load.

## Common Mistakes & How to Avoid Them

Mistake 1 — Mismatch between DataProvider column count and test method parameters:
// DataProvider returns 3 columns: email, password, status
@DataProvider(name = "creds")
public Object[][] data() {
    return new Object[][] { { "a@b.com", "pass123", 200 } };
}

// WRONG: Test only accepts 2 parameters — TestNG throws a runtime error
@Test(dataProvider = "creds")
public void test(String email, String password) { ... } // missing int status

// RIGHT: Parameters must match columns exactly
@Test(dataProvider = "creds")
public void test(String email, String password, int status) { ... }

Mistake 2 — Shared mutable state in parallel tests (race conditions):
// WRONG: A shared instance variable modified by multiple threads simultaneously
public class BadParallelTest {
    private Response lastResponse; // shared — race condition!

    @Test(dataProvider = "ids", dataProviderClass = TestData.class)
    public void test(int id) {
        lastResponse = given().get("/api/users/" + id); // different threads overwrite each other
    }
}

// RIGHT: Declare variables locally inside the test method
@Test(dataProvider = "ids", dataProviderClass = TestData.class)
public void test(int id) {
    Response response = given().get("/api/users/" + id); // local variable — thread-safe
}

Mistake 3 — Using parallel="methods" for tests with order dependencies:
// If testB depends on testA, running them in parallel violates the dependency
// Use parallel="tests" (at the <test> tag level) so each independent group runs in parallel
// while maintaining method order within each group

## How This Connects to Other Topics
DataProvider builds on TestNG annotations (the previous topic) — understanding the lifecycle is necessary to know when the data is loaded. Parallel execution with DataProvider connects to the Java thread-safety discussion from the Map topic (ConcurrentHashMap for storing parallel test results). The real-world scenario of data-driven API testing connects directly to the API Framework Design topic where DataProvider methods are often generated from external files.

## Quick-Reference Cheat Sheet
| @DataProvider Attribute | Purpose                                           |
|-------------------------|---------------------------------------------------|
| name                    | Identifier referenced by @Test(dataProvider=...) |
| parallel = true         | Run all data rows simultaneously                  |
| (default parallel=false)| Run data rows sequentially                        |

| @Test Attribute             | Purpose                                       |
|-----------------------------|-----------------------------------------------|
| dataProvider = "name"       | Link test to named DataProvider               |
| dataProviderClass = X.class | Use DataProvider from a different class       |

| parallel Level in testng.xml | Behavior                                    |
|------------------------------|---------------------------------------------|
| methods                      | Each @Test method runs in its own thread    |
| classes                      | Each test class runs in its own thread      |
| tests                        | Each <test> XML block in its own thread     |
| instances                    | Each test class instance in its own thread  |


═══════════════════════════════════════════════════
TOPIC 29: Testing Fundamentals — STLC, Test Levels, Test Pyramid and Test Types
═══════════════════════════════════════════════════

## What Is It?
The Software Testing Life Cycle (STLC) is the ordered sequence of phases that a testing team follows — from understanding requirements all the way through closure. Test Levels describe at what granularity testing happens (unit, integration, system, acceptance). The Test Pyramid is a visual model that guides how many tests you should have at each level. Test Types classify what aspect of the software is being verified (functional, non-functional, regression, smoke, sanity, exploratory).

## Why Does It Exist? (The Problem It Solves)
Without a structured process, testing is ad-hoc — testers jump straight to clicking around the UI, miss critical edge cases, have no traceability to requirements, and have no clear definition of "done." STLC gives a professional framework with entry and exit criteria for each phase. The Test Pyramid prevents teams from over-investing in slow, expensive UI tests when the same bugs could be caught faster and cheaper at the unit or API level.

## Where Most People Get Confused
- STLC is NOT the same as SDLC. SDLC = the whole software development process. STLC = the testing portion within SDLC.
- The Test Pyramid levels (bottom-to-top): Unit tests (many, fast, cheap) → Integration/API tests (medium) → UI/E2E tests (few, slow, expensive). Teams that invert the pyramid (mostly UI tests) have slow, brittle CI pipelines.
- Smoke testing = a quick check after a NEW BUILD is deployed to verify the most critical paths work before investing time in full regression. If smoke fails, the build is rejected immediately.
- Sanity testing = a quick focused check after a BUG FIX or minor change to verify that specific fix works and nothing obvious broke. Scope is narrower than smoke.
- Regression testing = re-running all (or a prioritized subset of) existing tests to ensure a change did not break previously working functionality.
- Static testing = reviewing artifacts WITHOUT executing code (code reviews, requirement walkthroughs, document inspection). Dynamic testing = executing the software.
- Exploratory testing = structured improvisation: the tester designs and executes tests simultaneously, using domain knowledge and curiosity to find unexpected bugs that scripted tests miss.

## Mental Model / Analogy
Think of building a skyscraper. STLC is the construction inspection checklist — foundation inspection, framing inspection, electrical inspection — each with its own sign-off before moving to the next floor. Test Levels match: unit = inspecting individual bolts, integration = inspecting floor-to-floor connections, system = inspecting the complete building, UAT = the owner walks through and confirms it matches their vision. The Test Pyramid is the ratio: thousands of bolt inspections, hundreds of connection checks, dozens of full walk-throughs.

## Core Mechanics (How It Actually Works)

STLC Phases (6 phases):
1. Requirement Analysis
   - Entry: Requirements are available
   - Activities: review requirements, identify testable requirements, raise queries
   - Exit: Requirement Traceability Matrix (RTM) drafted, doubts cleared

2. Test Planning
   - Entry: Requirement analysis complete
   - Activities: define scope, estimate effort, choose tools and environments, identify risks
   - Exit: Test Plan document signed off

3. Test Case Design and Development
   - Entry: Test Plan approved
   - Activities: write test cases, create test data, review test cases
   - Exit: Test cases reviewed and ready

4. Test Environment Setup
   - Entry: Test cases ready
   - Activities: set up servers, databases, tools; perform smoke test on environment
   - Exit: Environment is stable and accessible

5. Test Execution
   - Entry: Environment ready, test cases ready
   - Activities: execute tests, log defects, re-test fixed defects, regression test
   - Exit: All planned tests executed, critical defects resolved

6. Test Closure
   - Entry: Test execution complete
   - Activities: write test summary report, archive test artifacts, conduct lessons learned
   - Exit: Test Summary Report delivered and signed off

Test Levels:
- Unit Testing: tests a single class or method in isolation. Written and run by developers. Very fast (milliseconds). Catches coding bugs.
- Integration Testing: tests how two or more components work together (service + database, API + auth module). Catches interface and contract bugs.
- System Testing: tests the entire application as a whole against requirements. QA's main responsibility.
- UAT (User Acceptance Testing): tests from the end-user's perspective to confirm the product meets business needs. Performed by business stakeholders.

Test Pyramid (from base to apex):
            /   E2E / UI    \   (few — slow, expensive, fragile)
           /   API / Integration  \   (medium)
          /       Unit Tests       \  (many — fast, cheap, reliable)

Functional vs Non-Functional Testing:
- Functional: WHAT the system does (login works, API returns correct data, form saves correctly)
- Non-Functional: HOW WELL the system does it (performance, security, usability, reliability)

## Syntax / API Reference
There is no code syntax for STLC — it is a process, not a programming concept. However, here is how test types map to code:

// Smoke test — minimal, critical path only
@Test(groups = "smoke")
public void verifyAppIsReachable() {
    given().when().get("https://api.example.com/health")
        .then().statusCode(200);
}

// Regression test — full suite, tagged for CI
@Test(groups = "regression")
public void verifyUserCreation() { /* full test */ }

// Negative / non-functional — boundary check
@Test(groups = "regression")
public void verifyResponseTime() {
    given().when().get("/api/users")
        .then().time(lessThan(2000L)); // non-functional: response time check
}

## Real-World Implementation Example
Scenario: A QA team working on a REST API product structures their test suite according to the Test Pyramid and tags tests with groups for smoke, regression, and exploratory findings.

import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class PyramidStructuredTests {

    // LEVEL 1: Unit-level (pure Java logic — no HTTP call needed)
    // These run in <1ms and test calculation or transformation logic only
    public static String normalizeEmail(String email) {
        return email == null ? "" : email.trim().toLowerCase();
    }

    @Test(groups = "unit")
    public void normalizeEmail_nullInput_returnsEmpty() {
        assert normalizeEmail(null).equals("");
    }

    @Test(groups = "unit")
    public void normalizeEmail_withSpacesAndUppercase_normalized() {
        assert normalizeEmail("  ANURAG@TEST.COM  ").equals("anurag@test.com");
    }

    // LEVEL 2: API / Integration — verify service behavior
    @Test(groups = {"smoke", "regression"})
    public void getUser_validId_returns200() {
        given()
            .baseUri("https://reqres.in")
            .pathParam("id", 2)
        .when()
            .get("/api/users/{id}")
        .then()
            .statusCode(200)
            .body("data.id", equalTo(2));
    }

    // Non-functional: response time under 3 seconds
    @Test(groups = "performance")
    public void userList_responseTime_under3Seconds() {
        given().baseUri("https://reqres.in")
        .when().get("/api/users")
        .then().time(lessThan(3000L));
    }
}

## Where Is This Used in Production?
STLC is used in every organized QA team — at banks, telecoms, fintech, e-commerce companies. The Test Pyramid is referenced in Google's SRE book and Martin Fowler's writing on the topic. CI/CD pipelines implement the pyramid by running unit tests first (fast feedback), then integration tests, then a targeted smoke suite against the deployment. Exploratory testing sessions are standard in Agile sprint demos.

## Common Mistakes & How to Avoid Them

Mistake 1 — Inverted Test Pyramid (too many UI tests):
// WRONG mindset: "more UI tests = better coverage"
// 1 UI test for every 1 API test creates a slow, fragile pipeline
// A 2-second UI test for a login form tests the same logic as a 50ms API test
// RIGHT: Push test coverage as low in the pyramid as possible

Mistake 2 — Treating smoke and sanity as the same thing:
// WRONG: Running the full 300-test regression suite as a "smoke check" after each deploy
// That is regression testing, not smoke testing. Smoke = 5–10 critical path tests.

// RIGHT:
// Smoke = "does the app boot and are the main flows responding?" — run in < 2 minutes
// Sanity = "does THIS specific fix work?" — run after a targeted bug fix
// Regression = "did anything else break?" — run nightly or before release

Mistake 3 — Skipping Test Closure documentation:
// WRONG: "We ran all the tests, no more bugs, we are done"
// RIGHT: Produce a Test Summary Report with:
//   - Total tests planned vs executed vs passed vs failed vs skipped
//   - Defects found and their status
//   - Outstanding risks
// This is REQUIRED evidence for release sign-off in regulated industries

## How This Connects to Other Topics
STLC's Test Execution phase is where TestNG and Rest Assured automation fits in. The Test Pyramid's API layer is exactly what the entire Rest Assured section covers. Understanding functional vs non-functional testing gives context for the response time assertions (.time(lessThan(2000L))) used in Rest Assured. STLC's Test Case Design phase introduces ECP and BVA techniques covered in the next topic.

## Quick-Reference Cheat Sheet
| STLC Phase            | Key Output                           |
|-----------------------|--------------------------------------|
| Requirement Analysis  | RTM (draft), clarification queries   |
| Test Planning         | Test Plan document                   |
| Test Case Design      | Test cases, test data                |
| Environment Setup     | Configured, accessible test env      |
| Test Execution        | Defect reports, executed test results|
| Test Closure          | Test Summary Report                  |

| Test Level    | Who Runs It  | Scope                        |
|---------------|--------------|------------------------------|
| Unit          | Developers   | Single class/method          |
| Integration   | Dev + QA     | Two or more components       |
| System        | QA           | Full application             |
| UAT           | Business     | Business requirement fit     |

| Test Type     | What It Checks                       | When Run               |
|---------------|--------------------------------------|------------------------|
| Smoke         | Critical paths after a new build     | Every deployment       |
| Sanity        | Specific fix after a bug is resolved | After targeted fix     |
| Regression    | All existing functionality           | Before release, nightly|
| Exploratory   | Unscripted discovery of defects      | During sprints         |
| Performance   | Speed, load, stability               | Before release         |


═══════════════════════════════════════════════════
TOPIC 30: Testing Fundamentals — Defect Life Cycle, Severity vs Priority, RTM and Test Design Techniques
═══════════════════════════════════════════════════

## What Is It?
The Defect Life Cycle (also called Bug Life Cycle) is the sequence of states a defect goes through from discovery to closure. Severity measures how badly a defect impacts the functionality of the application. Priority measures how urgently the defect needs to be fixed from the business perspective. The Requirement Traceability Matrix (RTM) is a document that maps each requirement to its corresponding test cases, ensuring complete coverage. Test design techniques — Equivalence Class Partitioning (ECP), Boundary Value Analysis (BVA), and Decision Tables — are systematic methods for designing effective test cases from requirements.

## Why Does It Exist? (The Problem It Solves)
Without a defect life cycle, bugs are reported and then forgotten — no tracking of who is fixing them, whether they were verified, or why they were rejected. Without severity/priority distinction, every defect gets treated as equally urgent, causing teams to waste time on cosmetic issues while critical payment bugs wait. Without test design techniques, testers write tests based on intuition and miss predictable edge cases.

## Where Most People Get Confused
- Severity vs Priority is confusing because they often feel like the same thing. High severity + low priority example: the admin-only report generation crashes the server — it is severe technically, but only 2 people use it and the product ships tomorrow, so priority is low. Low severity + high priority example: the company logo on the homepage is blurry — functionally fine, but the CEO noticed it and demands it fixed today, so priority is high despite low technical impact.
- "Duplicate" status means the bug was already reported — it does NOT mean it is not real.
- "Deferred" means the fix is postponed to a future release — not the same as "Won't Fix."
- RTM maps bi-directionally: forward traceability (requirement → test case) proves you have tests for all requirements. Backward traceability (test case → requirement) proves you have not written tests for features that were never requested.
- ECP divides the input space into groups (partitions) where every value in the group is expected to behave identically. You test ONE representative value from each partition — not every possible value.
- BVA extends ECP by focusing on the values at the BOUNDARIES between partitions, because that is where bugs most commonly occur.

## Mental Model / Analogy
Defect life cycle = a customer complaint at a restaurant. The waiter logs the complaint (New). The chef reviews it (Open/Assigned). The chef either corrects the dish (In Progress) or says "the recipe is correct, this is not a defect" (Rejected). If corrected, the waiter serves the dish again and the customer confirms it is fixed (Verified/Closed).

Severity = how sick you would get eating the bad dish. Priority = how fast the restaurant needs to fix it for business reasons.

RTM = a school lesson plan cross-referenced against the exam. Every exam question (test case) should trace back to a lesson taught (requirement). If an exam question has no corresponding lesson, you are testing something that was never required.

ECP/BVA = a vending machine that accepts coins from $0.25 to $2.00. ECP: test $0.10 (invalid low), $1.00 (valid), $5.00 (invalid high) — one from each partition. BVA: test $0.24, $0.25, $0.26 (around the lower boundary) and $1.99, $2.00, $2.01 (around the upper boundary) — boundaries are where bugs live.

## Core Mechanics (How It Actually Works)

Defect Life Cycle States:
New → Assigned → Open → (In Progress) → Fixed → Retest → Verified → Closed
                   ↓                                  ↓
                Rejected (not a defect)           Reopened (fix did not work)
                   ↓
                Deferred (postponed to later release)
                   ↓
                Duplicate (already reported)

1. New        — QA logs the defect in the bug tracker
2. Assigned   — Test Lead/PM assigns it to the developer
3. Open       — Developer acknowledges and starts investigation
4. In Progress — Developer is actively working on the fix
5. Fixed      — Developer marks it fixed and returns to QA
6. Retest     — QA re-executes the original failing test case
7. Verified   — QA confirms the fix works as expected
8. Closed     — Both QA and dev agree the defect is resolved
9. Reopened   — QA finds the fix did not fully resolve the issue → back to Open
10. Rejected  — Developer or PM determines it is not a defect (working as designed)
11. Deferred  — Valid defect but postponed to a future release
12. Duplicate — The same defect was already reported under a different ticket

Severity Levels:
- Critical (S1): System crash, data loss, complete feature non-functional, payment failure
- Major (S2): Core feature broken but workaround exists
- Minor (S3): Feature works but behavior is slightly off or suboptimal
- Trivial (S4): Cosmetic issues (typos, minor UI alignment, wrong font)

Priority Levels:
- P1: Fix immediately (blocks release or is visible to all users)
- P2: Fix in current sprint
- P3: Fix in next sprint
- P4: Fix when time permits

Severity vs Priority Matrix:
| Scenario                                       | Severity | Priority |
|------------------------------------------------|----------|----------|
| Checkout payment crashes on all orders          | Critical | P1       |
| Admin bulk export crashes (used by 1 person)    | Critical | P3       |
| CEO's name is misspelled on the homepage        | Trivial  | P1       |
| Filter feature returns wrong results            | Major    | P2       |

RTM structure:
| Req ID | Requirement Description             | Test Case IDs             | Status  |
|--------|-------------------------------------|---------------------------|---------|
| REQ-01 | User can log in with valid credentials | TC-001, TC-002          | Passed  |
| REQ-02 | User cannot log in with wrong password | TC-003                  | Failed  |
| REQ-03 | User receives 401 with no token     | TC-004, TC-005            | Passed  |

Test Design Techniques:

ECP (Equivalence Class Partitioning):
Input: Age field that accepts 18–60.
Partitions:
  - Invalid (below): age < 18  → test one value, e.g., 10
  - Valid: 18 ≤ age ≤ 60       → test one value, e.g., 30
  - Invalid (above): age > 60  → test one value, e.g., 70
Result: 3 test cases cover the entire input space efficiently.

BVA (Boundary Value Analysis) — extends ECP by testing at boundaries:
Same age field: boundaries are at 18 and 60.
Test values: 17 (just below lower), 18 (lower boundary), 19 (just above lower),
             59 (just below upper), 60 (upper boundary), 61 (just above upper)
Result: 6 test cases focused on where bugs most commonly occur.

Decision Table — for inputs with multiple conditions:
| Email Valid? | Password Valid? | 2FA Passed? | Expected Outcome  |
|--------------|-----------------|-------------|-------------------|
| Yes          | Yes             | Yes         | Login success     |
| Yes          | Yes             | No          | 2FA failed error  |
| Yes          | No              | N/A         | Wrong password    |
| No           | N/A             | N/A         | User not found    |

Each row in the table becomes one test case. Decision tables are ideal when behavior depends on combinations of conditions.

## Real-World Implementation Example
Scenario: A QA applies BVA and ECP to design test cases for a REST API endpoint that accepts a quantity parameter between 1 and 100. The test cases are implemented as a TestNG DataProvider.

import org.testng.annotations.DataProvider;
import org.testng.annotations.Test;
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

public class QuantityBoundaryTest {

    // BVA test data for quantity field (valid range: 1–100)
    // Boundaries: 0|1|2 (lower) and 99|100|101 (upper)
    @DataProvider(name = "quantityBVA")
    public Object[][] quantityBVA() {
        return new Object[][] {
            { 0,   400 }, // just below lower boundary — invalid
            { 1,   200 }, // lower boundary — valid
            { 2,   200 }, // just above lower boundary — valid
            { 50,  200 }, // mid-range — valid (ECP representative value)
            { 99,  200 }, // just below upper boundary — valid
            { 100, 200 }, // upper boundary — valid
            { 101, 400 }, // just above upper boundary — invalid
        };
    }

    @Test(dataProvider = "quantityBVA")
    public void testQuantityValidation(int quantity, int expectedStatus) {
        given()
            .baseUri("https://reqres.in") // using reqres as standin
            .queryParam("per_page", quantity)
        .when()
            .get("/api/users")
        .then()
            // In a real API this would check the actual boundary validation
            .statusCode(expectedStatus);
    }
}

## Where Is This Used in Production?
Every QA team at a regulated company (banking, healthcare, insurance) maintains an RTM — it is an audit requirement for compliance certifications like ISO 9001 and SOC 2. Defect tracking is done in Jira, Bugzilla, or Azure DevOps — the states in those tools directly correspond to the defect life cycle phases. BVA is a fundamental technique taught in ISTQB Foundation Level and applied daily when designing test cases for form field validations, API parameter limits, and database constraints.

## Common Mistakes & How to Avoid Them

Mistake 1 — Logging a defect as Critical when it is Major:
// WRONG: QA marks every bug Critical to get faster developer attention
// This is called "bug inflation" — it destroys the credibility of severity ratings
// and causes developers to ignore Critical markers

// RIGHT: Use the severity definition strictly
// Critical = system is completely non-functional for users
// Major = important feature is broken but workaround exists

Mistake 2 — Reopening a defect without documenting what was retested:
// WRONG: Reopen the ticket with just "still failing"
// Developer does not know WHICH scenario failed

// RIGHT: Add a comment: "Retested on build 2.1.4 using test case TC-003.
// Issue still reproducible with input X. Screenshots attached."

Mistake 3 — Testing only the valid partition in ECP (ignoring the invalid partitions):
// WRONG: Only tests that valid inputs work
// Missing: tests that invalid inputs are correctly rejected

// RIGHT: ECP requires at least one test from EACH partition — valid AND invalid
// An API that does not validate invalid inputs is a security and data integrity risk

## How This Connects to Other Topics
The Defect Life Cycle's "Retest" phase is where your automated Rest Assured tests re-run after a developer marks a bug fixed. The RTM's test case IDs correspond directly to your @Test method names in TestNG — a good test method name should reference the requirement it verifies. BVA and ECP generate the data rows that feed into @DataProvider (the previous topic) for systematic boundary testing.

## Quick-Reference Cheat Sheet
| Defect Status | Meaning                                                 |
|---------------|---------------------------------------------------------|
| New           | Logged, not yet assigned                               |
| Assigned      | Assigned to developer                                  |
| Open          | Developer acknowledged                                 |
| Fixed         | Developer claims fix is ready                          |
| Retest        | QA is re-executing the failing test                    |
| Verified      | QA confirmed fix works                                 |
| Closed        | Both parties agree — resolved                          |
| Reopened      | Fix did not resolve issue                              |
| Rejected      | Not a defect (working as designed)                     |
| Deferred      | Valid but postponed to future release                  |
| Duplicate     | Already reported                                       |

| Technique | What It Does                | Test Count for range 1–100 |
|-----------|-----------------------------|----------------------------|
| No technique | Test every value          | 100 tests                  |
| ECP       | Test one per partition      | 3 tests (below, in, above) |
| BVA       | Test boundaries only        | 6 tests (3 per boundary)   |
| Decision Table | Test all condition combos | One row per combination  |

═══════════════════════════════════════════════════
TOPIC 31: Git Workflow — Everyday Commands and Advanced Operations
═══════════════════════════════════════════════════

## What Is It?
Git is a distributed version control system that tracks changes to source code over time. Every developer has a full copy of the repository — the entire history — on their local machine. The everyday workflow involves creating branches for features or fixes, staging and committing changes, syncing with the remote (origin), and integrating work from teammates. Advanced operations include rebasing, cherry-picking, stashing, and resetting.

## Why Does It Exist? (The Problem It Solves)
Without version control, teams email zipped folders, overwrite each other's work, and have no way to recover from mistakes. Git solves all of this: every change is tracked, multiple people can work on the same codebase simultaneously on isolated branches, merging combines work automatically, and every commit is a restore point. In automation testing, Git is essential because tests are code — they must be versioned, reviewed, and deployed like production code.

## Where Most People Get Confused
- git pull = git fetch + git merge. It fetches remote changes AND merges them into your current branch. git fetch only downloads changes without merging.
- git stash saves your uncommitted changes to a temporary stack and reverts your working directory to the last commit. Useful when you need to switch branches mid-task.
- git rebase vs git merge: both integrate changes from one branch into another. Merge creates a new "merge commit" and preserves the full history. Rebase replays your commits on top of the target branch — cleaner linear history but rewrites commit hashes. Never rebase a shared/public branch.
- git reset levels: --soft (moves HEAD, keeps staged changes), --mixed (moves HEAD, unstages changes but keeps files), --hard (moves HEAD, DISCARDS all changes — destructive). The three options confuse people because they all say "reset" but have dramatically different effects.
- git cherry-pick picks ONE specific commit from any branch and applies it to your current branch. It does NOT bring the entire branch — just that one commit.
- git push --force-with-lease is safer than --force. It refuses to force-push if the remote has commits you have not fetched, preventing you from overwriting someone else's work.

## Mental Model / Analogy
Git branches are like parallel timelines in a science fiction story. The main branch is the official timeline. Each feature branch is an alternate timeline where you make changes. Merging combines the alternate timeline back into the official one. Rebasing is like editing the alternate timeline to start from the latest point in the official timeline before merging. Cherry-picking is traveling to the alternate timeline, grabbing one specific invention, and bringing it back. Reset is a time machine that moves you back to an earlier point — how far back and what you bring with you depends on the mode (soft/mixed/hard).

## Core Mechanics (How It Actually Works)

Day-to-day workflow:

# 1. Clone a repo to your local machine
git clone https://github.com/company/automation-framework.git

# 2. Check current status of your working directory
git status

# 3. Create and switch to a new feature branch
git checkout -b feature/add-user-api-tests
# OR in modern Git:
git switch -c feature/add-user-api-tests

# 4. Stage specific files for commit
git add src/test/java/tests/UserApiTest.java
git add src/test/resources/testng.xml

# 5. Commit staged changes with a message
git commit -m "Add user CRUD API tests with DataProvider"

# 6. Push the branch to remote origin
git push -u origin feature/add-user-api-tests
# -u sets the upstream — subsequent pushes just need: git push

# 7. Update local main from remote (before raising a PR)
git checkout main
git pull origin main

# 8. Merge main into your branch to resolve conflicts before PR
git checkout feature/add-user-api-tests
git merge main
# OR rebase:
git rebase main   # replays your commits on top of latest main

Stash — save work-in-progress without committing:

# Save current uncommitted changes to the stash
git stash

# List all stashed snapshots
git stash list
# stash@{0}: WIP on feature/add-user-api-tests: a1b2c3d Add base test

# Apply the most recent stash and KEEP it in the stash list
git stash apply

# Apply the most recent stash and REMOVE it from the stash list
git stash pop

# Apply a specific stash by index
git stash apply stash@{1}

Cherry-pick — bring one specific commit to current branch:

# Find the commit hash you want
git log --oneline feature/hotfix-branch
# a9f1234 Fix null pointer in token extractor

# Cherry-pick that specific commit onto your current branch
git cherry-pick a9f1234

Reset — undo commits:

# --soft: move HEAD back, staged changes intact
git reset --soft HEAD~1   # undo last commit, keep changes staged

# --mixed (default): move HEAD back, unstage changes but keep files
git reset HEAD~1          # undo last commit, unstage changes

# --hard: move HEAD back, DISCARD all changes (DANGEROUS — irreversible)
git reset --hard HEAD~1   # undo last commit, all changes gone

Rebase interactive — clean up commits before pushing:

# Squash/reword last 3 commits before pushing
git rebase -i HEAD~3
# Opens editor — change "pick" to "squash" to combine commits

## Syntax / API Reference

# Common commands reference
git init                           # initialize a new repo
git clone <url>                    # clone remote repo
git status                         # show working tree status
git log --oneline --graph          # compact visual commit history
git diff                           # show unstaged changes
git diff --staged                  # show staged changes
git branch                         # list local branches
git branch -a                      # list all branches (local + remote)
git branch -d <branch>             # delete local branch (safe — won't delete if unmerged)
git branch -D <branch>             # force delete local branch
git checkout <branch>              # switch to existing branch
git checkout -b <new-branch>       # create and switch to new branch
git fetch origin                   # fetch remote changes (does NOT merge)
git pull origin main               # fetch + merge remote main
git push origin <branch>           # push branch to remote
git push --force-with-lease        # force push safely (checks remote first)
git merge <branch>                 # merge branch into current
git rebase <branch>                # rebase current onto branch
git stash                          # stash changes
git stash pop                      # apply and remove latest stash
git cherry-pick <hash>             # apply specific commit
git reset --soft HEAD~1            # undo last commit (keep staged)
git reset --hard HEAD~1            # undo last commit (discard changes)
git tag v1.0.0                     # create a tag at current commit
git log --oneline -10              # last 10 commits compact

## Real-World Implementation Example
Scenario: A QA engineer adds a new test file, raises a Pull Request, gets merge conflicts from a teammate's changes, and resolves them cleanly.

# Day 1: Start new feature branch from latest main
git checkout main
git pull origin main                              # get latest
git checkout -b feature/TC-42-order-api-tests     # new branch named after ticket

# Write your tests in IDE, then stage and commit
git add src/test/java/tests/OrderApiTest.java
git add src/test/resources/data/order_data.json
git commit -m "TC-42: Add Order API CRUD tests with boundary data"

# Day 2: Teammate merged changes to main — update your branch
git fetch origin                                  # fetch without merging
git log origin/main --oneline -5                  # inspect what changed

git rebase origin/main                            # replay your commits on top of latest main
# If conflicts:
# 1. Open conflicting file, resolve manually
# 2. git add <resolved-file>
# 3. git rebase --continue

# Push rebased branch (requires force-with-lease after rebase)
git push --force-with-lease

# Need to quickly fix a bug on main while mid-feature:
git stash                                         # save current work
git checkout main
git pull origin main
# ... make and commit the hotfix ...
git push origin main
git checkout feature/TC-42-order-api-tests
git stash pop                                     # restore your work

## Where Is This Used in Production?
Every software company uses Git — GitHub, GitLab, and Bitbucket are the most common hosting platforms. Automation test code lives in Git alongside application code. Pull Requests (PRs) are how code reviews happen — a QA submits a PR, teammates review the test cases, and a CI pipeline runs the tests before the PR is merged. Branch naming conventions (feature/, bugfix/, release/) are universal in professional teams.

## Common Mistakes & How to Avoid Them

Mistake 1 — Committing directly to main:
# WRONG: Working and committing on the main branch directly
git checkout main
# ... make changes ...
git commit -m "added tests"
git push origin main  # pushes untested code directly to main

# RIGHT: Always work on a feature branch; merge to main via PR after review
git checkout -b feature/my-tests
git commit -m "add tests"
git push origin feature/my-tests
# Raise PR → review → merge

Mistake 2 — Using git reset --hard without checking what you will lose:
# WRONG: Reset --hard without confirming you do not have uncommitted work
git reset --hard HEAD~3  # silently discards 3 commits worth of changes

# RIGHT: Check git status and git diff first, then use --soft or --mixed
# unless you are absolutely certain you want to discard everything

Mistake 3 — Rebasing a shared branch (breaks teammates' history):
# WRONG: Rebasing main or any branch that teammates have already pulled
git checkout main
git rebase feature/my-changes  # rewrites main's commits → teammates get conflicts

# RIGHT: Only rebase your OWN local feature branch that no one else has checked out
# Merge (not rebase) when integrating into shared branches

## How This Connects to Other Topics
Git is used in every CI/CD pipeline — the Maven topic covers how `mvn test` is triggered on every push. The `testng.xml` configured in the previous topic is the file specified in the Maven Surefire plugin configuration, committed in Git. The API Framework Design topic's project structure is a Git repository layout. Branching strategies (feature branching, trunk-based development) are directly tied to how CI/CD pipelines are triggered.

## Quick-Reference Cheat Sheet
| Task                          | Command                                      |
|-------------------------------|----------------------------------------------|
| Clone repo                    | git clone <url>                              |
| New feature branch            | git checkout -b feature/<name>               |
| Stage specific file           | git add <filepath>                           |
| Commit with message           | git commit -m "message"                      |
| Push branch (first time)      | git push -u origin <branch>                  |
| Update from remote (fetch+merge)| git pull origin main                       |
| Fetch only (no merge)         | git fetch origin                             |
| Save uncommitted work         | git stash                                    |
| Restore stashed work          | git stash pop                                |
| Pick one commit from another branch| git cherry-pick <hash>                  |
| Undo last commit (keep changes staged)| git reset --soft HEAD~1             |
| Undo last commit (discard changes) | git reset --hard HEAD~1               |
| Rebase onto latest main       | git rebase origin/main                       |
| Safe force push after rebase  | git push --force-with-lease                  |
| Compact history view          | git log --oneline --graph                    |


═══════════════════════════════════════════════════
TOPIC 32: Maven — Lifecycle, Dependencies and Plugins
═══════════════════════════════════════════════════

## What Is It?
Maven is a build automation tool for Java projects. It manages three things: project build lifecycle (compile → test → package → deploy in a defined order), dependency management (download and manage third-party libraries from the internet automatically), and plugins (extend the build process with additional tools like the Surefire plugin for running tests or the Allure plugin for reports). All configuration lives in a single file: pom.xml (Project Object Model).

## Why Does It Exist? (The Problem It Solves)
Before Maven, developers manually downloaded JAR files, placed them in a lib folder, and updated paths when versions changed. A project with 20 dependencies required 20 manual downloads, and each dependency might have its own dependencies (transitive dependencies). Maven solves all of this: you declare the libraries you need in pom.xml, Maven downloads them and their transitive dependencies automatically from Maven Central.

## Where Most People Get Confused
- The build lifecycle has three built-in lifecycles: default (compile, test, package, install, deploy), clean (delete build outputs), and site (generate project documentation). Running `mvn install` runs all phases from compile through install — not just install.
- Transitive dependencies: if your project depends on rest-assured, and rest-assured depends on jackson-databind, Maven automatically downloads jackson-databind too without you listing it. The catch: version conflicts between transitive dependencies can cause subtle runtime errors. `mvn dependency:tree` shows the full dependency hierarchy.
- <scope> in a dependency: compile (default — available everywhere), test (only in test classes — not in main app JAR), provided (available at compile time but not in the JAR — e.g., Servlet API), runtime (not needed for compile, only for runtime).
- The Surefire plugin runs your tests. It looks for classes matching `**/*Test.java`, `**/*Tests.java`, or `**/*TestCase.java` by default. If your test class is named differently, Surefire will silently skip it.
- Profiles let you configure different behaviour per environment without changing the main pom.xml — activate with `mvn test -P staging`.

## Mental Model / Analogy
Maven is like a factory production line with a quality control station. The pom.xml is the factory blueprint — it lists all the raw materials (dependencies), the machines (plugins), and the production stages (lifecycle phases). Running `mvn clean install` starts the entire assembly line: clean the floor (clean), cut the raw materials (compile), run quality checks (test), box the product (package), and put it in the warehouse (install to local .m2 repository). You do not manually operate each machine — you start the line and Maven does the rest.

## Core Mechanics (How It Actually Works)

pom.xml structure overview:

<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
                             http://maven.apache.org/xsd/maven-4.0.0.xsd">

    <modelVersion>4.0.0</modelVersion>

    <!-- Project identity -->
    <groupId>com.example</groupId>
    <artifactId>api-automation-framework</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>

    <!-- Properties — centralise version numbers -->
    <properties>
        <java.version>17</java.version>
        <testng.version>7.9.0</testng.version>
        <restassured.version>5.4.0</restassured.version>
        <maven.compiler.source>${java.version}</maven.compiler.source>
        <maven.compiler.target>${java.version}</maven.compiler.target>
    </properties>

    <!-- Dependencies -->
    <dependencies>
        <!-- Rest Assured — test scope: not included in production JAR -->
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>rest-assured</artifactId>
            <version>${restassured.version}</version>
            <scope>test</scope>
        </dependency>

        <!-- TestNG -->
        <dependency>
            <groupId>org.testng</groupId>
            <artifactId>testng</artifactId>
            <version>${testng.version}</version>
            <scope>test</scope>
        </dependency>

        <!-- Jackson for POJO serialization -->
        <dependency>
            <groupId>com.fasterxml.jackson.core</groupId>
            <artifactId>jackson-databind</artifactId>
            <version>2.16.1</version>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <!-- Surefire — runs TestNG/JUnit tests -->
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-surefire-plugin</artifactId>
                <version>3.2.5</version>
                <configuration>
                    <!-- Point to your testng.xml file -->
                    <suiteXmlFiles>
                        <suiteXmlFile>src/test/resources/testng.xml</suiteXmlFile>
                    </suiteXmlFiles>
                </configuration>
            </plugin>
        </plugins>
    </build>

</project>

Default Build Lifecycle Phases (in order — each includes all phases before it):

Phase               What Happens
validate            Check the project is correct and all information is available
compile             Compile src/main/java source code
test-compile        Compile src/test/java source code
test                Run tests with Surefire plugin
package             Package compiled code into JAR/WAR
integration-test    Run integration tests
verify              Run checks to verify the package is valid
install             Install the package into local .m2 repository
deploy              Copy final package to remote repository (Nexus, Artifactory)

// Most common commands:
// mvn clean         — delete the target/ folder
// mvn compile       — compile main source only
// mvn test          — compile and run tests
// mvn clean test    — clean then compile then test (most common in CI)
// mvn clean install — full lifecycle through install (builds the JAR + tests)
// mvn clean install -DskipTests  — build without running tests (use sparingly)

Transitive dependencies and dependency:tree:

// Your pom.xml only declares rest-assured
// But rest-assured itself needs json-path, xml-path, jackson, etc.
// Maven downloads ALL of them automatically.

// To see the full tree:
mvn dependency:tree
// Output:
// [INFO] com.example:api-framework:jar:1.0.0
// [INFO] +- io.rest-assured:rest-assured:jar:5.4.0:test
// [INFO] |  +- io.rest-assured:json-path:jar:5.4.0:test
// [INFO] |  +- com.fasterxml.jackson.core:jackson-databind:jar:2.15.2:test
// [INFO] |     +- com.fasterxml.jackson.core:jackson-annotations:jar:2.15.2:test

// Version conflict resolution — Maven uses "nearest definition" rule:
// If two paths lead to jackson-databind, Maven picks the version that is
// CLOSER to the root of the dependency tree. To override this:
<dependency>
    <groupId>com.fasterxml.jackson.core</groupId>
    <artifactId>jackson-databind</artifactId>
    <version>2.16.1</version>  <!-- explicit version wins -->
</dependency>

Maven Profiles:

<profiles>
    <profile>
        <id>qa</id>
        <properties>
            <base.url>https://qa-api.example.com</base.url>
        </properties>
    </profile>
    <profile>
        <id>staging</id>
        <properties>
            <base.url>https://staging-api.example.com</base.url>
        </properties>
    </profile>
</profiles>

// Activate profile from command line:
// mvn test -P qa
// mvn test -P staging

## Real-World Implementation Example
Scenario: A QA automation framework pom.xml with all common testing dependencies, the Surefire plugin configured for TestNG, and a profile that switches the base URL per environment.

<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0
                             http://maven.apache.org/xsd/maven-4.0.0.xsd"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">

    <modelVersion>4.0.0</modelVersion>
    <groupId>com.anurag</groupId>
    <artifactId>qa-automation</artifactId>
    <version>1.0.0</version>

    <properties>
        <maven.compiler.source>17</maven.compiler.source>
        <maven.compiler.target>17</maven.compiler.target>
        <base.url>https://reqres.in</base.url>  <!-- default -->
    </properties>

    <dependencies>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>rest-assured</artifactId>
            <version>5.4.0</version>
            <scope>test</scope>
        </dependency>
        <dependency>
            <groupId>org.testng</groupId>
            <artifactId>testng</artifactId>
            <version>7.9.0</version>
            <scope>test</scope>
        </dependency>
        <dependency>
            <groupId>com.fasterxml.jackson.core</groupId>
            <artifactId>jackson-databind</artifactId>
            <version>2.16.1</version>
        </dependency>
        <dependency>
            <groupId>io.rest-assured</groupId>
            <artifactId>json-schema-validator</artifactId>
            <version>5.4.0</version>
            <scope>test</scope>
        </dependency>
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-surefire-plugin</artifactId>
                <version>3.2.5</version>
                <configuration>
                    <suiteXmlFiles>
                        <suiteXmlFile>src/test/resources/testng.xml</suiteXmlFile>
                    </suiteXmlFiles>
                    <!-- Pass base.url as a system property to tests -->
                    <systemPropertyVariables>
                        <base.url>${base.url}</base.url>
                    </systemPropertyVariables>
                </configuration>
            </plugin>
        </plugins>
    </build>

    <profiles>
        <profile>
            <id>qa</id>
            <properties>
                <base.url>https://qa-api.example.com</base.url>
            </properties>
        </profile>
        <profile>
            <id>staging</id>
            <properties>
                <base.url>https://staging-api.example.com</base.url>
            </properties>
        </profile>
    </profiles>

</project>

// Read the system property in your test:
// String baseUrl = System.getProperty("base.url", "https://reqres.in");
// RestAssured.baseURI = baseUrl;

// Run against QA environment:
// mvn clean test -P qa

## Where Is This Used in Production?
Every Java project at a company uses Maven (or its successor Gradle). Jenkins CI pipelines execute `mvn clean test` as the build step. Nexus and Artifactory are the internal Maven repositories at large companies — private versions of Maven Central. The Surefire plugin's configuration is where you control TestNG suite files, system properties, and parallel thread counts for CI/CD pipelines.

## Common Mistakes & How to Avoid Them

Mistake 1 — Not using <scope>test</scope> for test dependencies:
<!-- WRONG: TestNG included in production JAR — increases artifact size unnecessarily -->
<dependency>
    <groupId>org.testng</groupId>
    <artifactId>testng</artifactId>
    <version>7.9.0</version>
    <!-- no scope = compile scope = included in production JAR -->
</dependency>

<!-- RIGHT: Test libraries must have test scope -->
<dependency>
    <groupId>org.testng</groupId>
    <artifactId>testng</artifactId>
    <version>7.9.0</version>
    <scope>test</scope>
</dependency>

Mistake 2 — Hardcoding URLs in test code instead of using Maven properties:
// WRONG: URL hardcoded — changing environments requires modifying source code
RestAssured.baseURI = "https://reqres.in";

// RIGHT: Read from system property set by Maven profile
RestAssured.baseURI = System.getProperty("base.url", "https://reqres.in");
// Then activate with: mvn test -P qa

Mistake 3 — Running mvn install when mvn test is sufficient:
// mvn install compiles, runs tests, packages, and installs the JAR locally
// For running tests only, this is wasteful

// RIGHT for CI test runs:
// mvn clean test    — compile, run tests, done (no packaging overhead)

## How This Connects to Other Topics
Maven's Surefire plugin is the bridge between Maven and TestNG — it reads your testng.xml and triggers the test run. Maven profiles are how you implement Environment & Configuration Management (the base URL changes per profile). The `mvn clean test` command is what CI/CD pipelines (Jenkins, GitHub Actions) call — connecting this topic to the CI/CD section in the API Framework Design topic.

## Quick-Reference Cheat Sheet
| Command                   | What It Does                                      |
|---------------------------|---------------------------------------------------|
| mvn clean                 | Delete target/ folder                             |
| mvn compile               | Compile main Java source                          |
| mvn test                  | Compile + run tests                               |
| mvn clean test            | Clean then compile then test (CI standard)        |
| mvn clean install         | Full lifecycle including packaging + local install|
| mvn clean install -DskipTests | Build without running tests                   |
| mvn test -P qa            | Run tests with QA profile active                  |
| mvn dependency:tree       | Show full dependency hierarchy                    |

| Dependency Scope | Available Where                                |
|------------------|------------------------------------------------|
| compile (default)| Main and test code; included in JAR            |
| test             | Test code only; NOT included in JAR            |
| provided         | Compile time only; excluded from JAR           |
| runtime          | Runtime only; included in JAR but not compile  |


═══════════════════════════════════════════════════
TOPIC 33: Selenium — Fundamentals, Locators and WebElements
═══════════════════════════════════════════════════

## What Is It?
Selenium WebDriver is a library that lets you control a real web browser programmatically — navigating to URLs, finding elements on the page, clicking buttons, typing text, reading values. A locator is a strategy for finding an HTML element on the page (by ID, CSS selector, XPath, etc.). A WebElement is the Java object you get back after finding an element — it represents that live DOM element and exposes methods like click(), sendKeys(), getText().

## Why Does It Exist? (The Problem It Solves)
Manual UI testing is slow, error-prone, and does not scale. Selenium automates repetitive browser interactions — login flows, form submissions, navigation — with millisecond precision and consistent execution. Unlike API testing (which tests the service layer), Selenium tests the actual user interface in a real browser, catching visual and DOM-level bugs that API tests cannot see.

## Where Most People Get Confused
- WebDriver is an INTERFACE. ChromeDriver, FirefoxDriver, EdgeDriver are IMPLEMENTATIONS. This is runtime polymorphism in action — your code uses WebDriver, the actual browser driver runs underneath.
- findElement() throws NoSuchElementException immediately if the element is not found. It does NOT wait. This is why waits (next topic) are essential.
- findElements() (plural) returns an empty List if nothing matches — no exception. This is the safe way to check "does this element exist?" without a try-catch.
- CSS selectors vs XPath: CSS selectors are faster and cleaner. XPath is more powerful for complex hierarchical traversal and text-based searches. For interviews, know both.
- Dynamic locators: element IDs generated by frameworks (like React) change with every page load. CSS class and attribute-based selectors, or XPath with contains(), are more robust for dynamic elements.

## Mental Model / Analogy
WebDriver is like a TV remote that controls a web browser instead of a TV. Each button on the remote is a method: navigate to channel (driver.get(url)), change input (sendKeys()), press select (click()), read the current display (getText()). The locator is the channel number you press — it tells the remote WHICH element on the screen to operate on. A good locator is like a stable channel number that does not change; a bad one is a frequency dial that drifts every time you use it.

## Core Mechanics (How It Actually Works)

Setting up WebDriver:

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;

public class BrowserSetup {

    public static WebDriver createDriver() {
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--start-maximized");
        // options.addArguments("--headless"); // uncomment for CI/CD (no GUI)

        WebDriver driver = new ChromeDriver(options);
        driver.manage().timeouts()
            .implicitlyWait(java.time.Duration.ofSeconds(10)); // discussed in waits topic
        return driver;
    }
}
// Modern Selenium 4: ChromeDriver auto-manages the chromedriver binary (no WebDriverManager needed in some setups)
// Selenium Manager is bundled in Selenium 4.6+ — handles driver binary automatically

Navigation commands:

WebDriver driver = new ChromeDriver();

driver.get("https://www.google.com");        // navigate to URL
driver.navigate().to("https://example.com"); // alternative navigation
driver.navigate().back();                    // browser back button
driver.navigate().forward();                 // browser forward button
driver.navigate().refresh();                 // refresh page

System.out.println(driver.getTitle());       // page title
System.out.println(driver.getCurrentUrl()); // current URL

driver.quit(); // close all browser windows and end WebDriver session
driver.close(); // close ONLY the current window (not all windows)

The eight locator strategies:

import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;

// 1. By.id — fastest, most reliable (if IDs are stable)
WebElement usernameField = driver.findElement(By.id("username"));

// 2. By.name — useful for form fields
WebElement passwordField = driver.findElement(By.name("password"));

// 3. By.className — finds by CSS class (use single class name)
WebElement loginBtn = driver.findElement(By.className("login-btn"));

// 4. By.tagName — finds all elements of an HTML tag (rarely used for single element)
WebElement body = driver.findElement(By.tagName("body"));

// 5. By.linkText — exact match on anchor tag text
WebElement forgotPasswordLink = driver.findElement(By.linkText("Forgot Password?"));

// 6. By.partialLinkText — partial match on anchor tag text
WebElement link = driver.findElement(By.partialLinkText("Forgot"));

// 7. By.cssSelector — CSS selector syntax — fast and readable
WebElement submitBtn = driver.findElement(By.cssSelector("#login-form button[type='submit']"));
// CSS selector syntax:
// #id          → element with that ID
// .class       → element with that class
// tag          → element by tag
// [attr=value] → element with attribute = value
// parent > child → direct child
// ancestor descendant → any descendant

// 8. By.xpath — most powerful, can search by text, parent traversal
WebElement heading = driver.findElement(By.xpath("//h1[text()='Welcome']"));
// XPath syntax:
// //tag[@attr='value']        — any element with attribute value
// //tag[contains(@class,'x')] — attribute CONTAINS a value (dynamic classes)
// //span[text()='Submit']     — element by exact text
// //div[@id='form']//input    — input inside a div with id 'form'
// /parent/child               — direct child
// (//button)[2]               — second button on the page (1-indexed)

Locator priority (best to worst for stability):
1. By.id — stable, fast
2. By.cssSelector with data-testid — if dev team adds test IDs
3. By.cssSelector — reliable when classes are semantic
4. By.xpath — use when CSS cannot reach the element (text search, parent traversal)
5. By.linkText / By.partialLinkText — only for anchor elements
6. By.className, By.name, By.tagName — use sparingly; less specific

WebElement methods:

WebElement element = driver.findElement(By.id("username"));

element.click();                        // click the element
element.sendKeys("anurag@test.com");    // type text
element.clear();                        // clear existing text
element.submit();                       // submit a form (same as clicking submit button)
element.getText();                      // get visible text content
element.getAttribute("placeholder");   // get HTML attribute value
element.isDisplayed();                  // is element visible? (not hidden by CSS)
element.isEnabled();                    // is element interactive? (not disabled)
element.isSelected();                   // is checkbox/radio selected?
element.getTagName();                   // "input", "button", "div" etc.

// Finding multiple elements — returns List (empty if none found)
java.util.List<WebElement> allLinks = driver.findElements(By.tagName("a"));
System.out.println("Total links: " + allLinks.size());

// Checking if element exists without exception:
boolean exists = !driver.findElements(By.id("error-message")).isEmpty();

## Real-World Implementation Example
Scenario: A QA automates the login flow on a web application, using reliable locators and verifying the result.

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.testng.Assert;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.BeforeMethod;
import org.testng.annotations.Test;

public class LoginTest {

    private WebDriver driver;

    @BeforeMethod
    public void setup() {
        driver = new ChromeDriver();
        driver.manage().window().maximize();
        driver.get("https://the-internet.herokuapp.com/login");
    }

    @Test
    public void validLogin_shouldRedirectToDashboard() {
        // Find username field by ID — most reliable locator
        WebElement usernameInput = driver.findElement(By.id("username"));
        usernameInput.clear();
        usernameInput.sendKeys("tomsmith");

        // Find password field by ID
        WebElement passwordInput = driver.findElement(By.id("password"));
        passwordInput.clear();
        passwordInput.sendKeys("SuperSecretPassword!");

        // Find submit button by CSS selector — more specific than tagName alone
        WebElement loginButton = driver.findElement(By.cssSelector("button[type='submit']"));
        loginButton.click();

        // Verify the success message is displayed
        WebElement successMessage = driver.findElement(By.cssSelector(".flash.success"));
        Assert.assertTrue(successMessage.isDisplayed(),
            "Success message was not displayed after login");
        Assert.assertTrue(successMessage.getText().contains("You logged into a secure area!"),
            "Unexpected message: " + successMessage.getText());

        // Verify URL changed to secure area
        Assert.assertTrue(driver.getCurrentUrl().contains("/secure"),
            "URL did not change to secure area. Current URL: " + driver.getCurrentUrl());
    }

    @Test
    public void invalidLogin_shouldShowErrorMessage() {
        driver.findElement(By.id("username")).sendKeys("wronguser");
        driver.findElement(By.id("password")).sendKeys("wrongpassword");
        driver.findElement(By.cssSelector("button[type='submit']")).click();

        // Verify error is shown
        WebElement errorMessage = driver.findElement(By.cssSelector(".flash.error"));
        Assert.assertTrue(errorMessage.isDisplayed(), "Error message not shown");
    }

    @AfterMethod
    public void teardown() {
        if (driver != null) driver.quit(); // always quit to free resources
    }
}

## Where Is This Used in Production?
Selenium WebDriver is the industry standard for browser automation. Every major QA framework — Cucumber-Selenium, TestNG-Selenium, JUnit-Selenium — builds on top of WebDriver. The locator knowledge tested in interviews is directly applicable in every Selenium project at every company. Understanding which locator to use and why is a daily decision in a QA engineer's work.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using XPath with absolute paths (fragile):
// WRONG: Any structural change in HTML breaks this completely
driver.findElement(By.xpath("/html/body/div[1]/div[2]/form/input[1]"));

// RIGHT: Use relative XPath or CSS selector
driver.findElement(By.xpath("//input[@id='username']"));
driver.findElement(By.cssSelector("input#username"));

Mistake 2 — Not calling clear() before sendKeys():
// WRONG: If the field already has text, sendKeys() APPENDS to it
driver.findElement(By.id("email")).sendKeys("anurag@test.com");
// If email already contained "old@test.com", result is "old@test.comanurag@test.com"

// RIGHT: Always clear first
WebElement email = driver.findElement(By.id("email"));
email.clear();
email.sendKeys("anurag@test.com");

Mistake 3 — Using driver.close() instead of driver.quit():
// WRONG: driver.close() only closes the current window
// If there is only one window, the driver process remains running — memory leak
driver.close();

// RIGHT: driver.quit() closes all windows AND kills the driver process
driver.quit();

## How This Connects to Other Topics
WebElement locators are used inside Page Object Model classes (the topic after waits) — locators are defined as fields in the page class and reused across test methods. The findElement() + NoSuchElementException connection leads directly into the Waits topic — the reason implicit waits exist. Dynamic locators with contains() are essential for any React or Angular application where generated IDs change per session.

## Quick-Reference Cheat Sheet
| Locator Strategy | Syntax                                 | Best For                        |
|------------------|----------------------------------------|---------------------------------|
| By.id            | By.id("submitBtn")                     | Most reliable when IDs are stable|
| By.cssSelector   | By.cssSelector("input.email-field")    | General purpose, fast           |
| By.xpath         | By.xpath("//button[text()='Login']")   | Text search, parent traversal   |
| By.name          | By.name("email")                       | Form fields with name attribute |
| By.className     | By.className("error-msg")              | Simple class-based selection    |
| By.linkText      | By.linkText("Forgot Password?")        | Anchor elements only            |
| By.tagName       | By.tagName("h1")                       | Tag-level queries               |

| WebElement Method    | Returns | Description                               |
|----------------------|---------|-------------------------------------------|
| click()              | void    | Clicks the element                        |
| sendKeys(text)       | void    | Types text into input field               |
| clear()              | void    | Clears current text in field              |
| getText()            | String  | Gets visible text content                 |
| getAttribute(attr)   | String  | Gets value of HTML attribute              |
| isDisplayed()        | boolean | True if element is visible                |
| isEnabled()          | boolean | True if element is interactive            |
| isSelected()         | boolean | True if checkbox/radio is checked         |


═══════════════════════════════════════════════════
TOPIC 34: Selenium — Waits, Synchronization and Advanced Interactions
═══════════════════════════════════════════════════

## What Is It?
Waits are the mechanism that synchronizes your test code with the browser's loading speed. Web pages load asynchronously — elements appear at different times depending on network speed and JavaScript execution. Without waits, your test tries to interact with an element that does not exist yet, throwing NoSuchElementException or StaleElementReferenceException. Advanced Interactions refers to complex user gestures — hover, drag-and-drop, right-click, keyboard combos, selecting from dropdowns, handling alerts, iframes, and multiple browser windows — that require special Selenium classes beyond basic click() and sendKeys().

## Why Does It Exist? (The Problem It Solves)
In a fast development machine with cached assets, tests pass. In CI with a slower network, they fail intermittently. The root cause is always timing. Explicit waits make your test wait for a SPECIFIC condition (element is clickable, URL changes, text appears) before proceeding — rather than sleeping for a fixed time. Advanced interactions exist because real user behavior is richer than click and type: users drag sliders, hover for dropdowns, press keyboard shortcuts, interact with popups.

## Where Most People Get Confused
- Implicit wait vs explicit wait: implicit wait is a global setting applied to ALL findElement() calls — it tells WebDriver to poll for up to N seconds before throwing NoSuchElementException. Explicit wait is applied to ONE specific condition. NEVER mix both — using both simultaneously causes unpredictable wait behavior because they interact in complex ways.
- Thread.sleep() is NEVER the right solution for synchronization in Selenium. It wastes fixed time even if the element appears in 0.1 seconds, and still fails if the element takes longer than the sleep duration.
- Fluent wait is an advanced form of explicit wait where you control the polling interval (how often to check) and which exceptions to ignore during polling.
- StaleElementReferenceException means the element was found earlier but the DOM was re-rendered (by JavaScript) and the old reference is now invalid. Solution: re-find the element.
- Actions class requires a final .perform() call — the interactions are queued and nothing executes until perform() is called.
- Alert handling: only works if a real JavaScript alert is present. You cannot use it for custom CSS modal dialogs — those are regular WebElements.
- Switching to an iframe: after calling driver.switchTo().frame(), ALL subsequent findElement() calls are scoped to that iframe's DOM. You must call driver.switchTo().defaultContent() to return to the main page.

## Mental Model / Analogy
Implicit wait = setting an alarm for 10 seconds before checking if someone is home. You always wait up to 10 seconds for any door. Explicit wait = only waiting for the specific person you need — "wait until Alice's car is in the driveway." Fluent wait = checking Alice's driveway every 5 seconds for up to 30 seconds, ignoring car alarms that fire during the check. Thread.sleep() = blindly waiting 30 seconds regardless of whether Alice arrived in 2 seconds or not at all.

## Core Mechanics (How It Actually Works)

Implicit Wait (global, applies to all findElement calls):

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import java.time.Duration;

WebDriver driver = new ChromeDriver();

// Set once — all findElement() calls wait up to 10 seconds before throwing
driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));

// WARNING: Do NOT mix implicit and explicit waits in the same test

Explicit Wait (condition-specific — recommended over implicit):

import org.openqa.selenium.support.ui.WebDriverWait;
import org.openqa.selenium.support.ui.ExpectedConditions;

WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(15));

// Wait until element is visible (present AND visible to user)
WebElement element = wait.until(
    ExpectedConditions.visibilityOfElementLocated(By.id("success-msg"))
);

// Wait until element is clickable (visible AND enabled)
WebElement btn = wait.until(
    ExpectedConditions.elementToBeClickable(By.cssSelector("button#submit"))
);

// Wait until URL contains a specific string
wait.until(ExpectedConditions.urlContains("/dashboard"));

// Wait until text appears in an element
wait.until(ExpectedConditions.textToBePresentInElementLocated(
    By.id("status"), "Complete"
));

// Wait until element DISAPPEARS (loading spinner gone)
wait.until(ExpectedConditions.invisibilityOfElementLocated(By.id("loading-spinner")));

Common ExpectedConditions:
// visibilityOfElementLocated(By)    — element exists in DOM and is visible
// elementToBeClickable(By)          — element is visible AND enabled
// presenceOfElementLocated(By)      — element exists in DOM (even if not visible)
// invisibilityOfElementLocated(By)  — element is gone or hidden
// textToBePresentInElement(el, text)— element's text contains the expected string
// urlContains(text)                 — current URL contains text
// titleContains(text)               — page title contains text
// alertIsPresent()                  — a JavaScript alert dialog is present
// numberOfElementsToBeMoreThan(By, n)— at least n elements match the locator

Fluent Wait (custom polling + exception ignoring):

import org.openqa.selenium.support.ui.FluentWait;
import java.util.function.Function;

FluentWait<WebDriver> fluentWait = new FluentWait<>(driver)
    .withTimeout(Duration.ofSeconds(30))           // max total wait
    .pollingEvery(Duration.ofSeconds(2))           // check every 2 seconds
    .ignoring(NoSuchElementException.class);       // ignore this exception during polling

WebElement element = fluentWait.until(
    d -> d.findElement(By.id("dynamic-content"))  // condition as lambda
);

Actions Class (complex user gestures):

import org.openqa.selenium.interactions.Actions;

Actions actions = new Actions(driver);

// Hover (mouse over)
WebElement menu = driver.findElement(By.id("nav-menu"));
actions.moveToElement(menu).perform();  // hover triggers dropdown

// Right-click (context menu)
WebElement element = driver.findElement(By.id("target"));
actions.contextClick(element).perform();

// Double-click
actions.doubleClick(element).perform();

// Drag and drop
WebElement source = driver.findElement(By.id("drag-handle"));
WebElement target = driver.findElement(By.id("drop-zone"));
actions.dragAndDrop(source, target).perform();

// Key combinations
actions.keyDown(org.openqa.selenium.Keys.CONTROL)
       .sendKeys("a")                    // Ctrl+A (select all)
       .keyUp(org.openqa.selenium.Keys.CONTROL)
       .perform();

// Chain multiple actions before performing
actions.moveToElement(menu)
       .pause(Duration.ofMillis(500))   // small pause between moves
       .click()
       .perform();                      // NOTHING executes until .perform()

Dropdowns — Select class:

import org.openqa.selenium.support.ui.Select;

WebElement dropdownElement = driver.findElement(By.id("country"));
Select dropdown = new Select(dropdownElement);

dropdown.selectByVisibleText("India");    // select option by display text
dropdown.selectByValue("IN");             // select option by value attribute
dropdown.selectByIndex(2);               // select option by position (0-based)

dropdown.getFirstSelectedOption().getText();        // get currently selected text
dropdown.getOptions();                              // list of all options

Alerts:

// Switch to the JS alert
org.openqa.selenium.Alert alert = driver.switchTo().alert();

alert.getText();    // read the alert message
alert.accept();     // click OK
alert.dismiss();    // click Cancel

// For prompt alerts — type text before accepting
alert.sendKeys("my input");
alert.accept();

Handling iframes:

// Switch into an iframe by index, name, or WebElement
driver.switchTo().frame(0);                          // by index
driver.switchTo().frame("iframeName");               // by name/id
driver.switchTo().frame(driver.findElement(By.id("myFrame"))); // by element

// Now interact with elements inside the iframe
driver.findElement(By.id("inside-frame-element")).click();

// MUST switch back to main page when done
driver.switchTo().defaultContent();

Handling multiple windows/tabs:

String originalWindow = driver.getWindowHandle(); // save original

driver.findElement(By.id("open-new-tab")).click(); // opens new tab

// Wait for second window to appear
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(5));
wait.until(d -> d.getWindowHandles().size() > 1);

// Switch to the new window
for (String handle : driver.getWindowHandles()) {
    if (!handle.equals(originalWindow)) {
        driver.switchTo().window(handle);
        break;
    }
}

// Interact with new window
System.out.println(driver.getTitle());

// Close new window and switch back
driver.close();
driver.switchTo().window(originalWindow);

## Real-World Implementation Example
Scenario: A QA tests a multi-step checkout form — hovers over a menu to reveal a dropdown link, waits for a form to load, fills it in, handles a confirmation alert, and verifies the order confirmation page.

import org.openqa.selenium.*;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.interactions.Actions;
import org.openqa.selenium.support.ui.*;
import org.testng.Assert;
import org.testng.annotations.*;
import java.time.Duration;

public class CheckoutFlowTest {

    private WebDriver driver;
    private WebDriverWait wait;

    @BeforeMethod
    public void setup() {
        driver = new ChromeDriver();
        driver.manage().window().maximize();
        wait = new WebDriverWait(driver, Duration.ofSeconds(15));
    }

    @Test
    public void completeCheckoutFlow() {
        driver.get("https://the-internet.herokuapp.com/");

        // Hover over "Hovers" link to show tooltip (demonstrates Actions)
        WebElement hoversLink = driver.findElement(By.linkText("Hovers"));
        new Actions(driver).moveToElement(hoversLink).perform();

        // Navigate to a form page
        driver.get("https://the-internet.herokuapp.com/inputs");

        // Explicit wait: wait until input field is visible
        WebElement numberInput = wait.until(
            ExpectedConditions.visibilityOfElementLocated(By.tagName("input"))
        );
        numberInput.clear();
        numberInput.sendKeys("42");

        // Simulate scrolling down using Actions
        new Actions(driver)
            .scrollByAmount(0, 300)  // scroll down 300px (Selenium 4)
            .perform();

        // Navigate to alerts demo
        driver.get("https://the-internet.herokuapp.com/javascript_alerts");

        // Click button that triggers a confirm dialog
        driver.findElement(By.cssSelector("button[onclick='jsConfirm()']")).click();

        // Wait for alert and handle it
        wait.until(ExpectedConditions.alertIsPresent());
        Alert alert = driver.switchTo().alert();
        Assert.assertEquals(alert.getText(), "I am a JS Confirm");
        alert.accept(); // click OK

        // Verify result
        WebElement result = wait.until(
            ExpectedConditions.visibilityOfElementLocated(By.id("result"))
        );
        Assert.assertEquals(result.getText(), "You clicked: Ok");
    }

    @AfterMethod
    public void teardown() {
        if (driver != null) driver.quit();
    }
}

## Where Is This Used in Production?
Explicit waits (WebDriverWait + ExpectedConditions) are in every production Selenium framework. Thread.sleep() is the #1 code review rejection point in Selenium projects. The Actions class is essential for testing Angular Material and React applications that rely on hover effects and drag-and-drop. Select class is used for any legacy HTML form with actual <select> elements. Alert handling appears whenever testing e-commerce confirmation dialogs or banking transaction confirmations.

## Common Mistakes & How to Avoid Them

Mistake 1 — Thread.sleep() for synchronization:
// WRONG: Fixed sleep — wastes time and still fails on slow machines
Thread.sleep(3000); // waits 3 seconds even if element appears in 0.1s

// RIGHT: Explicit wait for the specific condition
WebElement element = wait.until(
    ExpectedConditions.visibilityOfElementLocated(By.id("result"))
);

Mistake 2 — Mixing implicit and explicit waits:
// WRONG: Both set — they interact and cause double-waiting behavior
driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10)); // implicit
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(15)); // explicit
// These do NOT combine cleanly — pick ONE strategy per project

// RIGHT: Use ONLY explicit waits (more control, better error messages)

Mistake 3 — Forgetting to switch back from iframe:
// WRONG: After handling iframe content, next findElement() still scoped to iframe
driver.switchTo().frame("modalFrame");
driver.findElement(By.id("submit-in-frame")).click();
// Now trying to find element on main page — fails with NoSuchElementException
driver.findElement(By.id("main-page-element")).click(); // FAILS

// RIGHT: Always switch back after iframe interaction
driver.switchTo().frame("modalFrame");
driver.findElement(By.id("submit-in-frame")).click();
driver.switchTo().defaultContent(); // return to main document
driver.findElement(By.id("main-page-element")).click(); // now works

## How This Connects to Other Topics
Explicit waits are used inside Page Object Model methods (the next topic) — every page action method should wrap its element interaction in an appropriate wait. The Actions class connects to the locator topic because you need a precisely located element before performing complex gestures. Understanding waits is fundamental for the framework design topic — a robust PageObject always abstracts the wait logic away from the test code.

## Quick-Reference Cheat Sheet
| Wait Type      | How It Works                              | When To Use                      |
|----------------|-------------------------------------------|----------------------------------|
| Implicit Wait  | Polls all findElement() up to N seconds   | Avoid — hard to debug            |
| Explicit Wait  | Wait for a specific condition             | Standard approach                |
| Fluent Wait    | Custom poll interval + exception ignoring | Complex dynamic elements         |
| Thread.sleep() | Unconditional pause                       | Never for synchronization        |

| ExpectedCondition                    | Waits Until...                        |
|--------------------------------------|---------------------------------------|
| visibilityOfElementLocated(By)       | Element is in DOM and visible         |
| elementToBeClickable(By)             | Element is visible and enabled        |
| invisibilityOfElementLocated(By)     | Element is hidden or removed          |
| urlContains(text)                    | Current URL contains text             |
| alertIsPresent()                     | JavaScript alert is active            |
| textToBePresentInElementLocated(...)  | Element text contains expected value  |

| Interaction           | Class/Method                              |
|-----------------------|-------------------------------------------|
| Hover                 | new Actions(driver).moveToElement(el).perform() |
| Right-click           | actions.contextClick(el).perform()        |
| Drag and drop         | actions.dragAndDrop(src, target).perform()|
| Select dropdown       | new Select(el).selectByVisibleText("...")  |
| Handle JS alert       | driver.switchTo().alert().accept()        |
| Switch to iframe      | driver.switchTo().frame("name")           |
| Return from iframe    | driver.switchTo().defaultContent()        |
| Switch to new window  | driver.switchTo().window(handle)          |

═══════════════════════════════════════════════════
TOPIC 35: Selenium — Page Object Model and Framework Design
═══════════════════════════════════════════════════

## What Is It?
The Page Object Model (POM) is a design pattern for Selenium tests where each web page (or significant component) is represented by a dedicated Java class. The class encapsulates the page's locators and the actions you can perform on that page. Test classes interact with Page Object classes — they never call driver.findElement() directly. The framework layer surrounding POM adds: configuration management, driver initialization, test base classes, utilities (waits, screenshots), CI/CD integration, and reporting.

## Why Does It Exist? (The Problem It Solves)
Without POM, locators are scattered across dozens of test files. When the dev team renames one button, you update it in 30 places. With POM, the locator lives in ONE page class — update it in one place and all tests that use that page are fixed. POM also makes tests more readable because `loginPage.enterUsername("alice")` is clearer than `driver.findElement(By.id("user_field")).sendKeys("alice")`.

## Where Most People Get Confused
- Page Object methods should return void OR another Page Object (the one you navigate to after the action). A loginPage.clickLogin() method should return a DashboardPage object — this creates a "fluent" navigation chain and makes compile-time navigation guarantees.
- Page Factory is an alternative to manually calling driver.findElement(). You annotate WebElement fields with @FindBy and call PageFactory.initElements(driver, this) in the constructor — PageFactory then lazily initializes each element when it is first used.
- The difference between POM and Page Factory: POM is the DESIGN PATTERN (organization of code). Page Factory is a TECHNICAL IMPLEMENTATION DETAIL (how elements are found). You can use POM without Page Factory.
- Cross-browser testing: your test code stays the same. You pass different WebDriver implementations (ChromeDriver, FirefoxDriver, EdgeDriver) via a factory method or system property. Selenium Grid lets you run the same tests on multiple browsers/OS combinations simultaneously.
- RemoteWebDriver: instead of creating a local ChromeDriver, you create a RemoteWebDriver that connects to a Grid node (or a cloud grid like BrowserStack or Sauce Labs) and runs the browser there.

## Mental Model / Analogy
POM is like a building reception desk metaphor taken to its logical conclusion. Each floor of the building is a Page Object class. The reception desk (BasePage) has shared utilities — a fire exit map (driver), emergency contact (waits). Each floor (LoginPage, DashboardPage, CheckoutPage) has its own directory of rooms (locators) and a set of services it offers (action methods). Visitors (test methods) never wander the building themselves — they go to the desk and ask for a specific service ("take me to the login page and enter my credentials").

## Core Mechanics (How It Actually Works)

Project structure for a POM framework:

src/
├── main/java/
│   └── com/example/
│       ├── config/          Config.java, ConfigReader.java
│       ├── pages/           BasePage.java, LoginPage.java, DashboardPage.java
│       ├── utils/           DriverManager.java, WaitUtils.java, ScreenshotUtils.java
│       └── listeners/       TestListener.java, RetryAnalyzer.java
└── test/java/
    └── com/example/
        ├── base/            BaseTest.java
        └── tests/           LoginTest.java, DashboardTest.java
src/test/resources/
    ├── testng.xml
    └── config.properties

BasePage — shared utilities for all page objects:

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import java.time.Duration;

public class BasePage {

    protected WebDriver driver;
    protected WebDriverWait wait;

    public BasePage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(15));
    }

    protected void click(WebElement element) {
        wait.until(ExpectedConditions.elementToBeClickable(element)).click();
    }

    protected void type(WebElement element, String text) {
        wait.until(ExpectedConditions.visibilityOf(element));
        element.clear();
        element.sendKeys(text);
    }

    protected String getText(WebElement element) {
        wait.until(ExpectedConditions.visibilityOf(element));
        return element.getText();
    }
}

LoginPage — Page Object using @FindBy (Page Factory style):

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;

public class LoginPage extends BasePage {

    // Locators as annotated fields — lazily initialized by PageFactory
    @FindBy(id = "username")
    private WebElement usernameField;

    @FindBy(id = "password")
    private WebElement passwordField;

    @FindBy(css = "button[type='submit']")
    private WebElement loginButton;

    @FindBy(css = ".flash.error")
    private WebElement errorMessage;

    public LoginPage(WebDriver driver) {
        super(driver);
        PageFactory.initElements(driver, this); // initializes @FindBy fields
    }

    public LoginPage enterUsername(String username) {
        type(usernameField, username);
        return this; // fluent — returns same page for chaining
    }

    public LoginPage enterPassword(String password) {
        type(passwordField, password);
        return this;
    }

    public DashboardPage clickLogin() {
        click(loginButton);
        return new DashboardPage(driver); // returns the page we land on after login
    }

    public String getErrorMessage() {
        return getText(errorMessage);
    }
}

DashboardPage:

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;

public class DashboardPage extends BasePage {

    @FindBy(css = ".flash.success")
    private WebElement successBanner;

    @FindBy(id = "logout")
    private WebElement logoutButton;

    public DashboardPage(WebDriver driver) {
        super(driver);
        PageFactory.initElements(driver, this);
    }

    public boolean isSuccessMessageVisible() {
        return successBanner.isDisplayed();
    }

    public String getSuccessMessage() {
        return getText(successBanner);
    }

    public LoginPage logout() {
        click(logoutButton);
        return new LoginPage(driver); // back to LoginPage after logout
    }
}

BaseTest — manages driver lifecycle:

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.testng.annotations.AfterMethod;
import org.testng.annotations.BeforeMethod;

public class BaseTest {

    protected WebDriver driver;

    @BeforeMethod
    public void setUp() {
        ChromeOptions options = new ChromeOptions();
        // options.addArguments("--headless"); // uncomment for CI
        driver = new ChromeDriver(options);
        driver.manage().window().maximize();
    }

    @AfterMethod
    public void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }
}

Test class using POM — clean, readable, no driver calls:

import org.testng.Assert;
import org.testng.annotations.Test;

public class LoginTest extends BaseTest {

    @Test
    public void validLogin_shouldShowSuccessMessage() {
        LoginPage loginPage = new LoginPage(driver);
        driver.get("https://the-internet.herokuapp.com/login");

        DashboardPage dashboard = loginPage
            .enterUsername("tomsmith")     // fluent chaining
            .enterPassword("SuperSecretPassword!")
            .clickLogin();                 // returns DashboardPage

        Assert.assertTrue(dashboard.isSuccessMessageVisible(),
            "Success message not visible after login");
        Assert.assertTrue(dashboard.getSuccessMessage().contains("logged into a secure area"),
            "Unexpected message: " + dashboard.getSuccessMessage());
    }

    @Test
    public void invalidLogin_shouldShowError() {
        driver.get("https://the-internet.herokuapp.com/login");
        LoginPage loginPage = new LoginPage(driver);

        loginPage.enterUsername("wronguser")
                 .enterPassword("wrongpass")
                 .clickLogin(); // clicking login with wrong creds — do NOT capture DashboardPage return

        // Error message still on login page
        Assert.assertTrue(loginPage.getErrorMessage().contains("Your username is invalid"),
            "Error message not shown for invalid credentials");
    }
}

Cross-browser testing with RemoteWebDriver:

import org.openqa.selenium.WebDriver;
import org.openqa.selenium.remote.RemoteWebDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import java.net.URL;

public class CrossBrowserTest extends BaseTest {

    public WebDriver createRemoteDriver(String browser) throws Exception {
        ChromeOptions options = new ChromeOptions();
        // For Selenium Grid node running at this address:
        URL gridUrl = new URL("http://localhost:4444/wd/hub");
        return new RemoteWebDriver(gridUrl, options);
    }
}

testng.xml for cross-browser parallel execution:

<suite name="CrossBrowserSuite" parallel="tests" thread-count="2">
    <test name="Chrome Tests">
        <parameter name="browser" value="chrome"/>
        <classes><class name="com.example.tests.LoginTest"/></classes>
    </test>
    <test name="Firefox Tests">
        <parameter name="browser" value="firefox"/>
        <classes><class name="com.example.tests.LoginTest"/></classes>
    </test>
</suite>

## Real-World Implementation Example
The full example is embedded in the Core Mechanics section above — it shows the complete POM framework from BasePage through test class in a production-ready pattern.

## Where Is This Used in Production?
POM is the industry-standard Selenium framework pattern — it is the answer to "how do you structure your Selenium framework?" in every QA interview. Page Factory is used in many teams because it removes the boilerplate of calling driver.findElement() on every use. Companies like Google, Amazon, and every bank use this pattern scaled to hundreds of page classes. CI/CD integration uses Jenkins pipelines or GitHub Actions that call `mvn clean test` after every code push, running the full Selenium suite headlessly.

## Common Mistakes & How to Avoid Them

Mistake 1 — Putting driver.findElement() calls directly in test methods:
// WRONG: Locator duplicated across tests — brittle, hard to maintain
@Test
public void testLogin() {
    driver.findElement(By.id("username")).sendKeys("alice");
    driver.findElement(By.id("password")).sendKeys("pass");
    driver.findElement(By.css("button[type='submit']")).click();
}
// If button selector changes → update in every single test

// RIGHT: Use LoginPage — one locator change fixes all tests
@Test
public void testLogin() {
    new LoginPage(driver).enterUsername("alice").enterPassword("pass").clickLogin();
}

Mistake 2 — Having test assertions inside Page Object methods:
// WRONG: Page object is asserting — mixing responsibilities
public DashboardPage clickLogin() {
    loginButton.click();
    Assert.assertTrue(driver.getCurrentUrl().contains("/dashboard")); // assertion in POM!
    return new DashboardPage(driver);
}

// RIGHT: Page objects perform actions, tests do assertions
public DashboardPage clickLogin() {
    loginButton.click();
    return new DashboardPage(driver); // no assertion here
}
// In the test:
DashboardPage dashboard = loginPage.clickLogin();
Assert.assertTrue(dashboard.isLoaded()); // assertion in test

Mistake 3 — Creating a single massive "AllPagesTest" class:
// WRONG: 500-line test class with unrelated tests for login, checkout, profile
// RIGHT: One test class per page/feature — LoginTest, CheckoutTest, ProfileTest

## How This Connects to Other Topics
POM uses inheritance (BasePage → LoginPage, DashboardPage) — connecting to the OOP topic. Page Factory uses @FindBy annotations — a Java annotation concept. The BaseTest lifecycle methods (@BeforeMethod, @AfterMethod) connect to TestNG annotations. The ThreadLocal driver pattern (DriverManager.getDriver()) connects to the Listener topic where ITestListener takes screenshots using the same ThreadLocal reference.

## Quick-Reference Cheat Sheet
| POM Component    | Responsibility                                           |
|------------------|----------------------------------------------------------|
| BasePage         | Shared WebDriver, wait utilities, common element methods |
| Page Object      | Locators + action methods for one page/component         |
| BaseTest         | Driver init (@BeforeMethod), driver quit (@AfterMethod)  |
| Test Class       | Test scenarios using page objects + assertions           |
| Listener         | Screenshots on failure, report hooks                     |
| ConfigReader     | Read base URL, credentials from config.properties        |

| Page Factory     | How It Works                                             |
|------------------|----------------------------------------------------------|
| @FindBy(id="x")  | Locates element by ID when first accessed                |
| @FindBy(css="x") | Locates element by CSS selector                          |
| PageFactory.initElements(driver, this) | Wires up all @FindBy fields in the constructor |


═══════════════════════════════════════════════════
TOPIC 36: Java Records and Java Output / Code Prediction
═══════════════════════════════════════════════════

## What Is It?
A Java Record (introduced in Java 16 as a permanent feature) is a concise syntax for creating immutable data carrier classes. Instead of writing a class with private final fields, a constructor, getters, equals(), hashCode(), and toString() — all of which are boilerplate — a record declares all of this in a single line. Code prediction questions (common in Java interviews) test your understanding of execution order, the String pool, static blocks, and == versus .equals() by showing you a code snippet and asking: "what does this print?"

## Why Does It Exist? (The Problem It Solves)
Records solve the POJOs-as-data-bags problem. When a class exists ONLY to hold data (a DTO, an API request/response model), writing dozens of lines of boilerplate is noise. Records give you immutable data objects in one line. Code prediction questions exist in interviews because understanding WHAT Java outputs reveals whether a candidate truly understands execution order, memory model, and object identity — not just syntax.

## Where Most People Get Confused
- A record's fields are AUTOMATICALLY private final. You cannot make them mutable. If you need mutable fields, use a regular class.
- Record getter names do NOT follow the getFieldName() convention. For a field named email, the getter is email(), not getEmail(). This matters when Jackson or other frameworks expect JavaBean-style getters — you may need @JsonProperty annotations.
- == compares REFERENCES (memory addresses) in Java. .equals() compares VALUES (the content). For Strings: two String literals with the same value share one object in the String Pool, so == may return true. But new String("hello") creates a new object on the heap, so == returns false even if values match. The safe rule: always use .equals() for Strings.
- String Pool: String literals ("hello") are interned — stored in a pool so identical literals share one object. new String("hello") bypasses the pool and allocates a new heap object.
- Static block vs instance block vs main: static blocks run ONCE when the class is loaded (before main). Instance blocks run every time an object is created (before the constructor body but after the constructor call begins). Static fields are initialized before static blocks run.

## Mental Model / Analogy
A Java Record is a sealed envelope. Once you seal it (construct it), the contents cannot change. The envelope has a label on the outside (toString()) telling you what is inside. Two envelopes with identical contents are considered equal (equals/hashCode).

The String Pool is like a company telephone directory. When two departments both need the number for "Accounts" (the String "hello"), the directory only stores it once. Both departments point to the same entry (==). But if someone printed a private copy of that number on a sticky note (new String("hello")), they have a different physical copy even though the number is identical — so == says false.

## Core Mechanics (How It Actually Works)

Java Records:

// Traditional POJO — 30+ lines of boilerplate
public class UserOld {
    private final String name;
    private final String email;
    private final int age;

    public UserOld(String name, String email, int age) {
        this.name = name;
        this.email = email;
        this.age = age;
    }

    public String getName()  { return name; }
    public String getEmail() { return email; }
    public int getAge()      { return age; }

    @Override
    public boolean equals(Object o) { /* boilerplate */ return true; }

    @Override
    public int hashCode() { /* boilerplate */ return 0; }

    @Override
    public String toString() { return "User{name=" + name + ", email=" + email + "}"; }
}

// Record equivalent — ONE line replaces all of the above:
public record User(String name, String email, int age) {}

// Usage:
User u1 = new User("Alice", "alice@test.com", 28);
User u2 = new User("Alice", "alice@test.com", 28);

System.out.println(u1.name());          // "Alice"   — accessor (NOT getName())
System.out.println(u1.email());         // "alice@test.com"
System.out.println(u1.age());           // 28
System.out.println(u1);                 // User[name=Alice, email=alice@test.com, age=28]
System.out.println(u1.equals(u2));      // true — equals() compares field values
// u1.name = "Bob"; // COMPILE ERROR — fields are final

// Records with compact constructor for validation:
public record PositiveAmount(double value) {
    public PositiveAmount {  // compact constructor — no parameter list needed
        if (value <= 0) throw new IllegalArgumentException("Amount must be positive");
    }
}

// Records in API testing — use as request/response DTOs:
public record LoginRequest(String email, String password) {}
public record LoginResponse(String token, String userId) {}

// Usage in Rest Assured:
LoginRequest loginReq = new LoginRequest("eve.holt@reqres.in", "cityslicka");
// given().contentType("application/json").body(loginReq).when().post("/api/login")
// NOTE: Jackson needs configuration to handle records (works natively in Jackson 2.12+)

Code Prediction — Static Blocks and Execution Order:

public class OrderDemo {
    static int x = 10; // static field initialized first

    static {
        System.out.println("Static block 1: x = " + x); // x is already 10
        x = 20;
        System.out.println("Static block 1 end: x = " + x);
    }

    static {
        System.out.println("Static block 2: x = " + x); // x is now 20
    }

    public static void main(String[] args) {
        System.out.println("main: x = " + x);
    }
}

// Output:
// Static block 1: x = 10
// Static block 1 end: x = 20
// Static block 2: x = 20
// main: x = 20

Code Prediction — String Pool and == vs .equals():

public class StringPoolDemo {
    public static void main(String[] args) {
        String s1 = "hello";               // String literal — goes to String Pool
        String s2 = "hello";               // same literal — reuses Pool object
        String s3 = new String("hello");   // new keyword — creates new heap object
        String s4 = s3.intern();           // intern() adds s3's value to Pool, returns Pool ref

        System.out.println(s1 == s2);           // true  — same Pool object
        System.out.println(s1 == s3);           // false — s3 is a different heap object
        System.out.println(s1.equals(s3));      // true  — same content
        System.out.println(s1 == s4);           // true  — s4 points to the Pool object
        System.out.println(s3 == s4);           // false — s3 is heap, s4 is Pool
    }
}

// Key rule: ALWAYS use .equals() when comparing String values
// == on Strings tests identity (same memory address), not equality (same content)

Code Prediction — Constructor + Instance Initializer Order:

public class InitOrder {
    static { System.out.println("1. Static block"); }

    { System.out.println("3. Instance initializer block"); } // before constructor body

    public InitOrder() {
        System.out.println("4. Constructor body");
    }

    public static void main(String[] args) {
        System.out.println("2. main() starts");
        InitOrder obj1 = new InitOrder();
        InitOrder obj2 = new InitOrder();
    }
}

// Output:
// 1. Static block         ← class load, runs once
// 2. main() starts
// 3. Instance initializer block  ← runs for obj1 creation
// 4. Constructor body            ← runs for obj1 creation
// 3. Instance initializer block  ← runs again for obj2
// 4. Constructor body            ← runs again for obj2

Code Prediction — String concatenation with +:

public class StringConcatDemo {
    public static void main(String[] args) {
        String s = "Java";
        s = s + " 17";  // creates a NEW String object — "Java" is not modified

        System.out.println(s);          // "Java 17"
        System.out.println(s.length()); // 7

        // + with int: Java converts int to String automatically
        int x = 5;
        System.out.println("Result: " + x);       // "Result: 5"
        System.out.println("Sum: " + 1 + 2);      // "Sum: 12" — left-to-right, not math!
        System.out.println("Sum: " + (1 + 2));    // "Sum: 3"  — parentheses force math first
    }
}

// The "Sum: 12" vs "Sum: 3" output is a CLASSIC interview output question

## Real-World Implementation Example
Scenario: A QA framework uses Java Records as request/response DTOs in Rest Assured tests, replacing traditional POJOs with minimal boilerplate.

import io.restassured.RestAssured;
import org.testng.annotations.Test;
import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

// Request DTO as a record — immutable, concise, used once to send the request
public record CreateUserRequest(String name, String job) {}

// Response DTO as a record — @JsonIgnoreProperties handles extra fields in response
@JsonIgnoreProperties(ignoreUnknown = true)
public record CreateUserResponse(String id, String name, String job, String createdAt) {}

public class RecordApiTest {

    @Test
    public void createUser_withRecord() {
        // Records as request bodies work with Jackson 2.12+
        CreateUserRequest request = new CreateUserRequest("Anurag", "QA Engineer");

        CreateUserResponse response = given()
            .baseUri("https://reqres.in")
            .contentType("application/json")
            .body(request) // Jackson serializes the record to JSON
        .when()
            .post("/api/users")
        .then()
            .statusCode(201)
        .extract()
            .as(CreateUserResponse.class); // deserialize into record

        // Access record fields using accessor methods (NOT getters)
        System.out.println("Created user ID: " + response.id());
        System.out.println("Created at: " + response.createdAt());

        assert response.name().equals("Anurag");
        assert response.id() != null;
    }
}

## Where Is This Used in Production?
Records are used in modern Java microservices for DTOs and value objects — Spring Boot 3.x fully supports records in REST controllers and service layers. Jackson 2.12+ supports record serialization/deserialization. In test automation, records replace traditional POJOs for request/response models — reducing boilerplate without losing type safety. String pool and == vs equals questions are among the top 10 Java interview questions asked by companies in India and globally.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using getEmail() instead of email() for record accessors:
// WRONG: Records do not generate JavaBean-style getters
User u = new User("Alice", "alice@test.com", 28);
u.getName(); // NoSuchMethodError — method doesn't exist in a record

// RIGHT: Use the field name directly as the accessor
u.name();    // "Alice"
u.email();   // "alice@test.com"

Mistake 2 — Using == to compare String values in assertions:
// WRONG: This can silently pass or fail depending on whether strings are interned
String expected = "alice@test.com";
String actual = response.jsonPath().getString("email");
if (actual == expected) { ... } // unreliable

// RIGHT: Always use .equals() for String value comparison
if (actual.equals(expected)) { ... }
// In TestNG assertions:
Assert.assertEquals(actual, expected); // uses .equals() internally — correct

Mistake 3 — Assuming static blocks run every time an object is created:
// WRONG assumption: "static block runs in the constructor"
// Static blocks run ONCE when the CLASS is loaded by the JVM
// After that, they never run again — no matter how many objects you create

## How This Connects to Other Topics
Records connect to the Serialization/Deserialization topic — they are a cleaner alternative to traditional POJOs for Jackson integration. The static block execution order connects to OOP Keywords (static topic). The String Pool and == vs .equals() is directly tested in interview code prediction questions alongside String, StringBuffer, StringBuilder. Records are immutable by design, which connects to the final keyword from the OOP keywords topic.

## Quick-Reference Cheat Sheet
| Record Feature                   | Behavior                                         |
|----------------------------------|--------------------------------------------------|
| Declaration                      | public record User(String name, int age) {}      |
| Fields                           | Automatically private final                      |
| Accessor method                  | user.name() — NOT user.getName()                 |
| Constructor                      | Canonical constructor generated automatically    |
| Compact constructor (validation) | public User { if(age<0) throw... }               |
| equals/hashCode/toString         | Auto-generated based on all fields               |
| Mutability                       | Immutable — cannot change fields after creation  |

| String Comparison Rule           | == Result      | .equals() Result |
|----------------------------------|----------------|------------------|
| Two literals with same value     | true (pool)    | true             |
| Literal vs new String(same val)  | false (heap)   | true             |
| Two new String(same val)         | false          | true             |
| After .intern()                  | true (pool ref)| true             |
| RULE: Always use                 | NEVER for value| ALWAYS for value |


═══════════════════════════════════════════════════
TOPIC 37: Coding Problem — First Non-Repeating Character
═══════════════════════════════════════════════════

## What Is It?
This is a classic Java coding problem: given a String, find the first character that appears exactly once. For the input "aabbcde", the answer is 'c'. For "aabb", there is no non-repeating character. This problem tests your ability to use the Collections framework (specifically Map), think about time and space complexity, and write clean, readable code under interview conditions.

## Why Does It Exist? (The Problem It Solves)
This problem is a practical exercise in character frequency counting — a technique used in text analysis, search algorithms, data validation, and compression. In an interview, it tests whether you default to the O(n²) brute-force nested loop approach, or whether you know to use a HashMap for O(n) time complexity.

## Where Most People Get Confused
- Brute force (nested loops): scan each character, count how many times it appears in the rest of the string. This is O(n²) time. Fine for small strings, but fails in interviews where interviewers expect O(n).
- LinkedHashMap vs HashMap for this problem: you MUST preserve insertion order to find the FIRST non-repeating character. HashMap gives unpredictable iteration order. LinkedHashMap iterates in the order keys were first inserted, which matches character occurrence order.
- The frequency array optimization: for lowercase English letters only, you can use an int[26] array instead of a Map, where index 0 = 'a', index 1 = 'b', etc. This is O(n) time and O(1) space (26 is constant, not n). Interviewers love this optimization.
- Null vs -1 vs Optional as the "not found" return: returning -1 (index) is a common convention in Java standard library (indexOf). Returning Optional<Character> is more expressive in modern Java. Agree with the interviewer on the return type before coding.

## Mental Model / Analogy
Imagine counting votes for a student council election where each student can vote for any letter. You go through every vote (character) and tally marks next to each letter (Map<Character, Integer>). After counting, you walk through the ballots again IN THE ORDER they were cast (LinkedHashMap preserves order) and stop at the first letter that has exactly one tally mark. That letter is your first non-repeating character.

## Core Mechanics (How It Actually Works)

Approach 1 — LinkedHashMap (most commonly expected in interviews):

import java.util.LinkedHashMap;
import java.util.Map;

public class FirstNonRepeating {

    public static char findFirstNonRepeating(String s) {
        // Step 1: Count frequency of each character (LinkedHashMap preserves insertion order)
        Map<Character, Integer> frequencyMap = new LinkedHashMap<>();

        for (char c : s.toCharArray()) {
            frequencyMap.put(c, frequencyMap.getOrDefault(c, 0) + 1);
        }
        // After "aabbcde": {a=2, b=2, c=1, d=1, e=1}

        // Step 2: Walk through the map IN insertion order — first key with count 1 wins
        for (Map.Entry<Character, Integer> entry : frequencyMap.entrySet()) {
            if (entry.getValue() == 1) {
                return entry.getKey(); // first non-repeating character
            }
        }

        return '\0'; // null char — no non-repeating character found
    }

    public static void main(String[] args) {
        System.out.println(findFirstNonRepeating("aabbcde")); // 'c'
        System.out.println(findFirstNonRepeating("aabb"));    // '' (null char — none found)
        System.out.println(findFirstNonRepeating("stress"));  // 't'
        System.out.println(findFirstNonRepeating("a"));       // 'a'
        System.out.println(findFirstNonRepeating(""));        // '' (empty string)
    }
}

// Time:  O(n) — two passes through the string
// Space: O(k) — where k is the number of distinct characters (at most 26 for lowercase)

Approach 2 — Frequency array (O(1) space, lowercase only):

public static char findFirstNonRepeatingArray(String s) {
    // 26 slots, one per lowercase letter: index 0='a', 1='b', ... 25='z'
    int[] freq = new int[26];

    // Pass 1: count frequencies
    for (char c : s.toCharArray()) {
        freq[c - 'a']++;  // 'a' - 'a' = 0, 'b' - 'a' = 1, etc.
    }

    // Pass 2: walk the ORIGINAL string in order — first char with freq[c-'a']==1 wins
    for (char c : s.toCharArray()) {
        if (freq[c - 'a'] == 1) {
            return c;
        }
    }

    return '\0';
}

// Time:  O(n)
// Space: O(1) — array size is fixed at 26 regardless of input size

Approach 3 — Java 8 Streams (shows modern Java knowledge):

import java.util.*;
import java.util.stream.*;
import java.util.function.*;

public static Optional<Character> findFirstNonRepeatingStream(String s) {
    return s.chars()
        .mapToObj(c -> (char) c)                            // IntStream → Stream<Character>
        .collect(Collectors.groupingBy(                     // group by character
            Function.identity(),                            // key = the character itself
            LinkedHashMap::new,                             // use LinkedHashMap for order
            Collectors.counting()                           // value = count
        ))
        .entrySet()
        .stream()
        .filter(e -> e.getValue() == 1)                     // only count-1 entries
        .map(Map.Entry::getKey)                             // extract the character
        .findFirst();                                       // first match as Optional
}

// Usage:
Optional<Character> result = findFirstNonRepeatingStream("aabbcde");
result.ifPresent(c -> System.out.println("First non-repeating: " + c)); // 'c'

## Real-World Implementation Example
Scenario: The complete solution with edge case handling, unit tests, and a walk-through of the algorithm step-by-step.

import org.testng.Assert;
import org.testng.annotations.DataProvider;
import org.testng.annotations.Test;
import java.util.LinkedHashMap;
import java.util.Map;

public class FirstNonRepeatingTest {

    // Main algorithm
    public static Character findFirstNonRepeating(String input) {
        if (input == null || input.isEmpty()) return null;

        Map<Character, Integer> freq = new LinkedHashMap<>();
        for (char c : input.toCharArray()) {
            freq.merge(c, 1, Integer::sum); // Java 8 merge: add 1 if key exists, insert 1 if new
        }

        for (Map.Entry<Character, Integer> entry : freq.entrySet()) {
            if (entry.getValue() == 1) return entry.getKey();
        }

        return null; // no non-repeating character
    }

    // Data-driven tests using DataProvider
    @DataProvider(name = "testCases")
    public Object[][] testCases() {
        return new Object[][] {
            { "aabbcde",   'c'  }, // first non-repeating is 'c'
            { "stress",    't'  }, // 't' appears once: s(2),t(1),r(1),e(1)... wait, 't'=1
            { "a",         'a'  }, // single character — it's non-repeating
            { "aabb",      null }, // all repeat — return null
            { "",          null }, // empty string — return null
            { "abcabc",    null }, // a=2, b=2, c=2 — all repeat
            { "abcd",      'a'  }, // all appear once — first is 'a'
        };
    }

    @Test(dataProvider = "testCases")
    public void testFindFirstNonRepeating(String input, Character expected) {
        Character actual = findFirstNonRepeating(input);
        Assert.assertEquals(actual, expected,
            "Input: \"" + input + "\" | Expected: " + expected + " | Got: " + actual);
    }
}

// Walk-through for "stress":
// s → freq: {s=1}
// t → freq: {s=1, t=1}
// r → freq: {s=1, t=1, r=1}
// e → freq: {s=1, t=1, r=1, e=1}
// s → freq: {s=2, t=1, r=1, e=1}
// s → freq: {s=3, t=1, r=1, e=1}
// Iterate in order: s(3)→skip, t(1)→RETURN 't'
// Answer: 't'

## Where Is This Used in Production?
Character frequency analysis is used in full-text search engines, spell checkers, data compression (Huffman coding), and duplicate detection. The LinkedHashMap frequency pattern is reused across many problems: most frequent element, unique characters, grouping anagrams. In coding rounds at companies like Cognizant, Infosys, Wipro, TCS, and product companies, frequency map problems appear in the first or second round.

## Common Mistakes & How to Avoid Them

Mistake 1 — Using HashMap instead of LinkedHashMap (wrong iteration order):
// WRONG: HashMap order is unpredictable — might return 'd' instead of 'c' for "aabbcde"
Map<Character, Integer> freq = new HashMap<>(); // non-deterministic order!

// RIGHT: LinkedHashMap preserves insertion order = character order in the string
Map<Character, Integer> freq = new LinkedHashMap<>();

Mistake 2 — Nested loops O(n²):
// WRONG: For each character, count all occurrences — O(n²) time
for (int i = 0; i < s.length(); i++) {
    int count = 0;
    for (int j = 0; j < s.length(); j++) {
        if (s.charAt(i) == s.charAt(j)) count++;
    }
    if (count == 1) return s.charAt(i);
}
// Works but is O(n²) — unacceptable for large inputs

// RIGHT: Two-pass O(n) with LinkedHashMap

Mistake 3 — Not handling null/empty input:
// WRONG: Causes NullPointerException or ArrayIndexOutOfBoundsException
public static char find(String s) {
    for (char c : s.toCharArray()) { ... } // NPE if s is null
}

// RIGHT: Guard clause at the top
if (input == null || input.isEmpty()) return null;

## How This Connects to Other Topics
This problem uses the Map topic (LinkedHashMap specifically) directly — reinforcing the ordering difference between HashMap and LinkedHashMap. The Stream solution uses the Java 8 Stream API topic (Collectors.groupingBy, Function.identity). The DataProvider test structure is the TestNG DataProvider topic in action. The time complexity discussion connects to choosing ArrayList vs LinkedList based on performance requirements.

## Quick-Reference Cheat Sheet
| Approach          | Time Complexity | Space Complexity | Works For        |
|-------------------|-----------------|------------------|------------------|
| Nested loops      | O(n²)           | O(1)             | Any chars        |
| LinkedHashMap     | O(n)            | O(k) distinct    | Any chars        |
| Frequency array   | O(n)            | O(1) — 26 fixed  | Lowercase only   |
| Stream approach   | O(n)            | O(k) distinct    | Any chars        |

Key code patterns:
// Count with getOrDefault:
freq.put(c, freq.getOrDefault(c, 0) + 1);

// Count with merge (Java 8):
freq.merge(c, 1, Integer::sum);

// Iterate LinkedHashMap in insertion order:
for (Map.Entry<Character, Integer> e : freq.entrySet()) {
    if (e.getValue() == 1) return e.getKey();
}


═══════════════════════════════════════════════════
TOPIC 38: API Test Framework Design, CI/CD, Reporting and Best Practices
═══════════════════════════════════════════════════

## What Is It?
API Test Framework Design is the discipline of organizing all the pieces of a Rest Assured test project — configuration, utilities, test data, client classes, tests, and reports — into a coherent, maintainable structure. CI/CD integration means your tests run automatically on every code commit without human intervention. Reporting tools (Allure, Extent Reports) transform TestNG's XML output into rich HTML dashboards. Best practices are the collection of architectural decisions that make a framework scale from 10 tests to 1000 without becoming a maintenance burden.

## Why Does It Exist? (The Problem It Solves)
A test file with 50 tests is manageable. A test suite with 500 tests across 20 services, with multiple environments, parallel execution, retry logic, a CI pipeline, and team review — that requires intentional architecture. Without it: tests break each other, environment configuration is hardcoded everywhere, nobody can add a new test without reading 10 other files to understand the pattern. Framework design solves discoverability, maintainability, and CI readiness at scale.

## Where Most People Get Confused
- The framework is NOT the tests. The tests are what verify behavior. The framework is the infrastructure that makes tests easy to write, run, and maintain.
- Environment configuration should come from OUTSIDE the code (properties files, environment variables, Maven profiles) — never from hardcoded strings in test classes.
- WireMock mocking: in a real microservices system, your service under test may call 5 other services. You do not want live calls to payment, email, and inventory services during tests. WireMock starts a stub HTTP server that responds with configured payloads — your service calls WireMock, not the real services.
- Response time assertions are NOT performance testing. Checking `.time(lessThan(2000L))` in Rest Assured is a basic health indicator. Real performance testing (load testing under concurrent users) requires JMeter, Gatling, or k6.
- Allure vs Extent: Allure produces interactive, beautiful reports and integrates deeply with TestNG via @Step annotations. Extent is simpler to set up and has a familiar HTML table style. Both are vastly better than the default TestNG HTML report.
- The "single responsibility" principle for test methods: each test should verify ONE behavior with ONE assertion group. A test called `testAllUserOperations()` that creates, reads, updates, and deletes in one method is impossible to maintain and reports failures without clarity.

## Mental Model / Analogy
Think of a factory that produces cars. The test framework is the factory building and equipment — the conveyor belt (CI pipeline), the quality control stations (test assertions), the inventory storage (test data), the product manual (documentation). The tests themselves are the quality checks performed at each station. A well-designed factory can test a new car model by swapping components without rebuilding the factory. A poorly designed one requires rebuilding from scratch for every new model.

## Core Mechanics (How It Actually Works)

Complete project structure:

api-automation-framework/
├── pom.xml
├── src/
│   ├── main/java/com/example/
│   │   ├── clients/
│   │   │   ├── BaseApiClient.java       # base RestAssured spec setup
│   │   │   ├── UserClient.java          # methods for /api/users endpoints
│   │   │   └── AuthClient.java          # login, token management
│   │   ├── models/
│   │   │   ├── request/
│   │   │   │   └── CreateUserRequest.java   # POJOs or Records for request bodies
│   │   │   └── response/
│   │   │       └── UserResponse.java        # POJOs for deserializing responses
│   │   ├── config/
│   │   │   └── ConfigManager.java       # reads config.properties
│   │   └── utils/
│   │       ├── LogUtils.java
│   │       └── TestDataGenerator.java
│   └── test/java/com/example/
│       ├── base/
│       │   └── BaseTest.java            # @BeforeClass setup, @AfterClass cleanup
│       ├── tests/
│       │   ├── UserApiTest.java
│       │   └── AuthApiTest.java
│       └── listeners/
│           ├── TestListener.java        # ITestListener for logging/screenshots
│           └── RetryAnalyzer.java
├── src/test/resources/
│   ├── testng.xml
│   ├── config/
│   │   ├── config.properties            # default (dev)
│   │   ├── qa.properties
│   │   └── staging.properties
│   └── testdata/
│       └── users.json
└── .github/workflows/
    └── test.yml                         # GitHub Actions CI pipeline

ConfigManager — read environment config:

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;

public class ConfigManager {

    private static final Properties properties = new Properties();

    static {
        // Read the env name from system property (set by Maven profile)
        String env = System.getProperty("env", "dev");
        String fileName = "config/" + env + ".properties";

        try (InputStream is = ConfigManager.class
                .getClassLoader().getResourceAsStream(fileName)) {
            if (is != null) {
                properties.load(is);
            }
        } catch (IOException e) {
            throw new RuntimeException("Cannot load config: " + fileName, e);
        }
    }

    public static String getBaseUrl() {
        return properties.getProperty("base.url");
    }

    public static int getTimeout() {
        return Integer.parseInt(properties.getProperty("timeout.seconds", "10"));
    }
}

// config/dev.properties:
// base.url=https://reqres.in
// timeout.seconds=10

// config/qa.properties:
// base.url=https://qa.mycompany.com
// timeout.seconds=15

BaseApiClient:

import io.restassured.RestAssured;
import io.restassured.builder.RequestSpecBuilder;
import io.restassured.specification.RequestSpecification;

public class BaseApiClient {

    protected final RequestSpecification requestSpec;

    public BaseApiClient() {
        requestSpec = new RequestSpecBuilder()
            .setBaseUri(ConfigManager.getBaseUrl())
            .setContentType("application/json")
            .build();
    }
}

UserClient — API-specific methods:

import io.restassured.response.Response;
import static io.restassured.RestAssured.*;

public class UserClient extends BaseApiClient {

    public Response getUser(int id) {
        return given(requestSpec)
            .pathParam("id", id)
        .when()
            .get("/api/users/{id}");
    }

    public Response createUser(Object requestBody) {
        return given(requestSpec)
            .body(requestBody)
        .when()
            .post("/api/users");
    }

    public Response updateUser(int id, Object requestBody) {
        return given(requestSpec)
            .pathParam("id", id)
            .body(requestBody)
        .when()
            .put("/api/users/{id}");
    }

    public Response deleteUser(int id) {
        return given(requestSpec)
            .pathParam("id", id)
        .when()
            .delete("/api/users/{id}");
    }
}

Clean test using the client:

import io.restassured.response.Response;
import org.testng.Assert;
import org.testng.annotations.Test;

public class UserApiTest extends BaseTest {

    private final UserClient userClient = new UserClient();

    @Test(groups = {"smoke", "regression"})
    public void getUser_validId_returns200AndCorrectEmail() {
        Response response = userClient.getUser(2);

        Assert.assertEquals(response.getStatusCode(), 200,
            "Unexpected status code for GET user 2");

        String email = response.jsonPath().getString("data.email");
        Assert.assertNotNull(email, "Email should not be null");
        Assert.assertTrue(email.contains("@"), "Invalid email format: " + email);
    }

    @Test
    public void createUser_validBody_returns201WithId() {
        CreateUserRequest newUser = new CreateUserRequest("Anurag", "QA Engineer");
        Response response = userClient.createUser(newUser);

        Assert.assertEquals(response.getStatusCode(), 201);
        Assert.assertNotNull(response.jsonPath().getString("id"),
            "Response should contain an assigned ID");
    }
}

GitHub Actions CI pipeline (test.yml):

name: API Test Suite

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout code
        uses: actions/checkout@v3

      - name: Set up Java 17
        uses: actions/setup-java@v3
        with:
          java-version: '17'
          distribution: 'temurin'

      - name: Run tests (QA environment)
        run: mvn clean test -Denv=qa

      - name: Upload TestNG report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: testng-report
          path: target/surefire-reports/

WireMock basic stub (awareness):

import com.github.tomakehurst.wiremock.WireMockServer;
import static com.github.tomakehurst.wiremock.client.WireMock.*;

// Start WireMock server (acts as a fake API)
WireMockServer wireMockServer = new WireMockServer(8080);
wireMockServer.start();

// Configure a stub response
wireMockServer.stubFor(
    get(urlEqualTo("/api/users/1"))
        .willReturn(
            aResponse()
                .withStatus(200)
                .withHeader("Content-Type", "application/json")
                .withBody("{\"id\": 1, \"name\": \"Mock User\"}")
        )
);

// Now your test sends requests to localhost:8080 — no real API needed
// Tests are fast, isolated, and offline-capable

wireMockServer.stop();

Allure Reporting — annotations:

import io.qameta.allure.*;

@Epic("User Management")           // top-level grouping
@Feature("Get User")               // feature under the epic
public class UserApiTest {

    @Test
    @Story("Get user by valid ID")  // user story
    @Description("Verify GET /api/users/{id} returns 200 and correct email")
    @Severity(SeverityLevel.CRITICAL)
    public void getUser_validId() {
        // Test code
    }
}

// Generate Allure report after test run:
// mvn allure:serve

## Real-World Implementation Example
The complete framework structure and code snippets are embedded in the Core Mechanics section above — they represent a production-grade pattern.

## Where Is This Used in Production?
Every professional QA team uses some variant of this framework pattern. The ConfigManager → BaseApiClient → specific client hierarchy is the standard in Java API test automation. GitHub Actions CI is used at startups; Jenkins is used at enterprises. Allure is the current industry-standard report tool in Java test automation. WireMock is used in every microservices project where testing one service in isolation from its dependencies is necessary.

## Common Mistakes & How to Avoid Them

Mistake 1 — One giant test class with all tests:
// WRONG: UserApiTest.java with 200 test methods
// RIGHT: UserGetTest.java, UserCreateTest.java, UserDeleteTest.java
// One class per resource + operation group = easier maintenance and clearer reporting

Mistake 2 — Hardcoding the base URL in test code:
// WRONG:
RestAssured.baseURI = "https://reqres.in"; // hardcoded in every class

// RIGHT: ConfigManager reads from properties file selected by Maven profile
RestAssured.baseURI = ConfigManager.getBaseUrl(); // one line, environment-agnostic

Mistake 3 — Treating response time assertions as performance tests:
// WRONG assumption: "our API passes the 2-second assertion so we are fine for load"
// The .time() check in Rest Assured tests ONE request from ONE thread
// A real performance test sends 1000 concurrent requests

// RIGHT: Use .time(lessThan(2000L)) for basic health checks only
// Use JMeter, Gatling, or k6 for actual load and performance testing

## How This Connects to Other Topics
This topic is the culmination of the entire course. The client class pattern uses OOP (inheritance from BaseApiClient), the request/response models use Serialization/Deserialization, tests use TestNG annotations and DataProvider, the CI pipeline calls Maven lifecycle phases, WireMock awareness connects to integration testing fundamentals, and Allure annotations connect to the Listeners/Reporting topic.

## Quick-Reference Cheat Sheet
| Framework Layer     | Class/File              | Responsibility                          |
|---------------------|-------------------------|-----------------------------------------|
| Configuration       | ConfigManager.java      | Read base URL, timeouts from properties |
| Base client         | BaseApiClient.java      | Build reusable RequestSpecification     |
| API client          | UserClient.java         | API-specific methods (getUser, etc.)    |
| Request models      | models/request/         | POJOs/Records for request bodies        |
| Response models     | models/response/        | POJOs/Records for deserialization       |
| Test base           | BaseTest.java           | @BeforeClass / @AfterClass setup        |
| Tests               | tests/UserApiTest.java  | Test logic + assertions only            |
| Listeners           | TestListener.java       | Screenshots, logging, retry             |
| CI config           | .github/workflows/      | Run tests on every push                 |
| Report              | Allure / Extent         | Human-readable HTML dashboard           |

| Best Practice               | Why It Matters                                    |
|-----------------------------|---------------------------------------------------|
| One test = one behavior     | Clear failure messages, easy maintenance          |
| Config outside code         | Same tests run on dev/QA/staging without edits    |
| Client classes for API calls| Centralized endpoint definitions, DRY             |
| ThreadLocal for parallel    | Thread-safe driver/spec per test thread           |
| Retry for flaky tests only  | Do not hide real bugs with retry logic            |
| Meaningful test names       | Reports are readable by non-technical stakeholders|
