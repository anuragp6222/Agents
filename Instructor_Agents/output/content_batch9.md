
═══════════════════════════════════════════════════
TOPIC 39: JsonPath and Response Extraction in REST Assured
═══════════════════════════════════════════════════

## What Is It?
**JsonPath** is a query language for JSON — the same idea as XPath for XML. In REST Assured, `JsonPath` is the object you use to navigate a JSON response body and extract specific values. You can pull out a single string field, an integer, a nested object value, or an entire array from a JSON response using a simple dot-notation expression. REST Assured gives you two ways to use it: inline inside `.then().body("path", matcher)` assertions, or by extracting the full `Response` object and then calling `.jsonPath().getString("path")`.

## Why Does It Exist? (The Problem It Solves)
Without JsonPath, you would have to deserialise the entire response into a POJO every time you want to read a single field. That requires writing a POJO class, annotating it, and wiring it up — just to read one string. JsonPath gives you lightweight, on-the-fly access to any part of the response without defining a class. It is ideal for quick assertions in test code where you do not need the full type-safety of a POJO.

## Where Most People Get Confused
- **Dot notation navigates nested objects.** `"data.address.city"` means: go into the `data` object, then into `address`, then read `city`.
- **Array indexing uses bracket notation.** `"data[0].id"` reads the `id` of the first element in the `data` array.
- **`getList("data")`** returns a `List<Map<String,Object>>` when `data` is an array of objects. If `data` is an array of primitives (e.g., array of strings), it returns `List<String>`.
- **JsonPath in `.body()` vs `.jsonPath()`** — In the inline `.then().body("path", matcher)` style, the path goes directly. When you extract to a `Response` object and call `.jsonPath()`, you call methods like `.getString()`, `.getInt()`, `.getList()`.
- **`extract().path("field")` is a shortcut** — `.extract().path("data.id")` returns the value of that single field directly without creating a full `JsonPath` object.

## Mental Model / Analogy
JsonPath is like the GPS address system for your JSON response. The response is the city. `data.address.city` is like "go to the Data district, find the Address street, read the City number." Array indices (`data[0]`) are like "first building on Data street." You do not need to walk the whole city — you just give the GPS the address and it takes you straight there.

## Core Mechanics (How It Actually Works)

**JsonPath expressions:**

| Expression | Meaning |
|---|---|
| `"name"` | Top-level field `name` |
| `"data.email"` | Field `email` inside object `data` |
| `"data[0].id"` | Field `id` of first element of array `data` |
| `"data.id"` | Collects `id` from EVERY element of `data` array → returns `List` |
| `"data.find { it.id == 2 }.email"` | Groovy-style filter (advanced) |
| `"$.store.book[*].author"` | JSONPath standard wildcard notation |

**Extraction methods on `JsonPath` object:**

```java
JsonPath jp = response.jsonPath();
String   val  = jp.getString("data.email");
int      id   = jp.getInt("data.id");
boolean  flag = jp.getBoolean("data.active");
List<?>  list = jp.getList("data");
Map<?,?> obj  = jp.getMap("data.address");
```

## Syntax / API Reference

```java
// Style 1 — inline assertion (most common)
given().when().get("/api/users/2")
    .then()
    .statusCode(200)
    .body("data.email", equalTo("janet.weaver@reqres.in"))
    .body("data.id",    equalTo(2));

// Style 2 — extract Response, then use jsonPath()
Response response = given().when().get("/api/users/2");
String email = response.jsonPath().getString("data.email");
int    id    = response.jsonPath().getInt("data.id");

// Style 3 — extract().path() shortcut for a single value
String email2 = given().when().get("/api/users/2")
    .then().extract().path("data.email");

// Style 4 — extract full JsonPath object for multiple reads
JsonPath jp = given().when().get("/api/users?page=2")
    .then().extract().jsonPath();
List<String> emails   = jp.getList("data.email");
List<Integer> ids     = jp.getList("data.id");
int totalCount        = jp.getInt("total");
```

## Real-World Implementation Examples

**Example 1 — Chaining API calls using extracted values**

```java
// Step 1: Create a user and capture the auto-generated ID
String newUserId = given()
    .contentType("application/json")
    .body("{\"name\": \"Anurag\", \"job\": \"QA\"}")
.when()
    .post("/api/users")
.then()
    .statusCode(201)
.extract()
    .path("id");  // extract the id assigned by the server

// Step 2: Use the extracted id to retrieve the user
given()
    .pathParam("id", newUserId)
.when()
    .get("/api/users/{id}")
.then()
    .statusCode(200)
    .body("data.id", equalTo(Integer.parseInt(newUserId)));
```

**Example 2 — Extracting and asserting on an array response**

```java
import java.util.List;

@Test
public void validateUserListFields() {
    JsonPath jp = given()
        .queryParam("page", 2)
    .when()
        .get("/api/users")
    .then()
        .statusCode(200)
    .extract()
        .jsonPath();

    // Assert total count from pagination metadata
    int total = jp.getInt("total");
    Assert.assertEquals(total, 12, "Total user count mismatch");

    // Get all emails from the data array
    List<String> emails = jp.getList("data.email");
    Assert.assertEquals(emails.size(), 6, "Should have 6 users on page 2");

    // Verify every email contains "@"
    for (String email : emails) {
        Assert.assertTrue(email.contains("@"), "Invalid email: " + email);
    }

    // Get specific user by index
    String firstUserName = jp.getString("data[0].first_name");
    Assert.assertNotNull(firstUserName, "First user name should not be null");
}
```

## Where Is This Used in Production?
- Contract testing: extract the response schema version field and assert it matches the expected API version.
- Data-driven chaining: extract `orderId` from a POST response, pass it to a GET and then a DELETE in sequence.
- Dashboard reporting tests: extract multiple aggregate fields (`total`, `count`, `averageScore`) in one `jsonPath()` call and assert all of them.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Using `getString` on an integer field**
```java
// WRONG — returns "2" as string, subsequent Integer.parseInt is fragile
String id = jp.getString("data.id");

// CORRECT — read the type the JSON actually is
int id = jp.getInt("data.id");
```

**Mistake 2 — Using `getList("data")` expecting `List<String>` when data is array of objects**
```java
// WRONG — data is array of objects, not strings
List<String> users = jp.getList("data"); // returns List<Map> not List<String>

// CORRECT — get a specific field from each element
List<String> emails = jp.getList("data.email"); // collects "email" from every element
```

**Mistake 3 — Forgetting `.extract()` before `.path()`**
```java
// WRONG — .then() returns ValidatableResponse, not extraction
String name = given().when().get("/users/1").then().path("data.name"); // compile error

// CORRECT
String name = given().when().get("/users/1").then().extract().path("data.name");
```

## How This Connects to Other Topics
JsonPath is the lightweight alternative to full POJO **Deserialization** (Topic 4). Use JsonPath for quick reads in test assertions; use POJO deserialization when you need the object across multiple methods or test steps. The extracted values often feed into **Chained Request** patterns where a POST response ID is used in the next GET request.

## Quick-Reference Cheat Sheet

| Task | Code |
|---|---|
| Single string field | `jp.getString("data.email")` |
| Single int field | `jp.getInt("data.id")` |
| All values of field in array | `jp.getList("data.email")` |
| Specific array element | `jp.getString("data[0].first_name")` |
| Extract single value shortcut | `.extract().path("data.id")` |
| Extract full jsonPath object | `.extract().jsonPath()` |
| Inline body assertion | `.body("data.id", equalTo(2))` |


═══════════════════════════════════════════════════
TOPIC 40: Selenium — Locating Strategies
═══════════════════════════════════════════════════

## What Is It?
A **locating strategy** (also called a **locator**) is how Selenium finds a specific HTML element on a web page so it can interact with it — click it, type into it, read its text. Selenium provides eight built-in locator types through the `By` class. Each locator type corresponds to a different HTML attribute or structural property of the element. Choosing the right locator directly determines how stable your tests are: a fragile locator breaks every time the UI changes; a robust locator survives most UI refactors.

## Why Does It Exist? (The Problem It Solves)
A web page is a tree of HTML elements. Selenium needs an unambiguous way to point at exactly one element (or a group of elements) on that tree. Without locators, there is no way to say "click THIS button" rather than "click any button." Different attributes (id, class, name, XPath position) provide different degrees of uniqueness and stability.

## Where Most People Get Confused
- **`By.id()` is the fastest and most reliable** — but only if the developer gave the element a unique, stable `id` attribute. Many modern frameworks generate dynamic IDs like `btn_12345` that change on every page load — these are useless for testing.
- **`By.cssSelector()` is generally preferred over `By.xpath()`** — CSS selectors are faster to evaluate and easier to read. Use XPath only when CSS cannot express what you need (e.g., finding a parent element, or finding by text content).
- **Absolute XPath vs Relative XPath** — Absolute XPath (`/html/body/div[1]/form/input[2]`) breaks if a single element is added anywhere above it. Relative XPath (`//input[@name='username']`) is resilient. Never use absolute XPath in test automation.
- **`By.linkText()` requires an exact, complete match** — `By.partialLinkText()` matches a substring.
- **`findElements()` (plural) returns a `List<WebElement>`** and never throws `NoSuchElementException` — if nothing is found, it returns an empty list. `findElement()` (singular) throws if nothing is found.

## Mental Model / Analogy
Think of a web page as a city directory. You want to find "Alice's Bakery." You can locate it by:
- **id** — its unique national business registration number (most precise, fastest lookup)
- **name** — the business name (usually unique but could have duplicates)
- **className** — its business category ("bakery") — returns all bakeries in town
- **tagName** — type of establishment ("shop") — very broad
- **linkText** — the exact sign text above the door
- **cssSelector** — a combination of street + category + sign colour
- **xpath** — GPS coordinates calculated from a known landmark ("3rd shop to the right of the city hall")

## Core Mechanics (How It Actually Works)

**All 8 locator types:**

| Locator | `By` method | Matches on |
|---|---|---|
| ID | `By.id("login-btn")` | `id="login-btn"` attribute |
| Name | `By.name("username")` | `name="username"` attribute |
| Class Name | `By.className("btn-primary")` | `class="btn-primary"` attribute (single class only) |
| Tag Name | `By.tagName("input")` | HTML tag type |
| Link Text | `By.linkText("Sign In")` | Exact text of an `<a>` element |
| Partial Link Text | `By.partialLinkText("Sign")` | Partial text of an `<a>` element |
| CSS Selector | `By.cssSelector("#login-btn")` | CSS selector expression |
| XPath | `By.xpath("//button[@id='login-btn']")` | XPath expression |

**CSS Selector cheat sheet:**

| Pattern | Meaning |
|---|---|
| `#myId` | Element with id="myId" |
| `.myClass` | Element with class="myClass" |
| `input[name='email']` | `<input>` with name="email" |
| `div.container > button` | `<button>` directly inside `<div class="container">` |
| `input[type='submit']` | `<input>` with type="submit" |
| `div#header .nav-link` | `.nav-link` inside `<div id="header">` |

**XPath cheat sheet:**

| Pattern | Meaning |
|---|---|
| `//input[@id='email']` | Any `<input>` with id="email" |
| `//button[text()='Login']` | `<button>` with exact text "Login" |
| `//button[contains(text(),'Log')]` | `<button>` whose text contains "Log" |
| `//div[@class='form']//input` | Any `<input>` inside a `<div class="form">` |
| `(//input[@type='text'])[2]` | The SECOND text input on the page |

## Syntax / API Reference

```java
WebDriver driver = new ChromeDriver();
driver.get("https://example.com/login");

// Single element
WebElement emailField = driver.findElement(By.id("email"));
WebElement submitBtn  = driver.findElement(By.cssSelector("button[type='submit']"));
WebElement signInLink = driver.findElement(By.linkText("Sign In"));

// Multiple elements
List<WebElement> allLinks    = driver.findElements(By.tagName("a"));
List<WebElement> errorLabels = driver.findElements(By.className("error-msg"));

// Interactions
emailField.sendKeys("user@example.com");
submitBtn.click();
String buttonText = submitBtn.getText();
String placeholder = emailField.getAttribute("placeholder");
boolean isDisplayed = submitBtn.isDisplayed();
boolean isEnabled   = submitBtn.isEnabled();
```

## Real-World Implementation Examples

**Example 1 — Login form automation with robust locators**

```java
public class LoginTest {

    WebDriver driver;

    @BeforeMethod
    public void setup() {
        driver = new ChromeDriver();
        driver.manage().window().maximize();
        driver.get("https://the-internet.herokuapp.com/login");
    }

    @Test
    public void testValidLogin() {
        // By.id — most reliable when IDs are stable
        WebElement usernameField = driver.findElement(By.id("username"));
        WebElement passwordField = driver.findElement(By.id("password"));

        // By.cssSelector — targeting the submit button by type attribute
        WebElement loginButton = driver.findElement(By.cssSelector("button[type='submit']"));

        usernameField.sendKeys("tomsmith");
        passwordField.sendKeys("SuperSecretPassword!");
        loginButton.click();

        // Assert success message
        WebElement successMsg = driver.findElement(By.cssSelector(".flash.success"));
        Assert.assertTrue(successMsg.isDisplayed(), "Success message not shown");
        Assert.assertTrue(successMsg.getText().contains("You logged into a secure area"));
    }

    @AfterMethod
    public void tearDown() {
        driver.quit();
    }
}
```

**Example 2 — Dynamic table reading with findElements and XPath**

```java
@Test
public void readTableData() {
    driver.get("https://the-internet.herokuapp.com/tables");

    // Get all rows in the table body
    List<WebElement> rows = driver.findElements(
        By.xpath("//table[@id='table1']/tbody/tr")
    );
    System.out.println("Total rows: " + rows.size());

    // Read the Last Name cell from each row
    for (WebElement row : rows) {
        WebElement lastNameCell = row.findElement(By.xpath(".//td[1]")); // relative xpath from row
        System.out.println("Last Name: " + lastNameCell.getText());
    }

    // Find the row where Last Name = "Smith" and click Edit
    WebElement smithEditLink = driver.findElement(
        By.xpath("//td[text()='Smith']/following-sibling::td//a[text()='edit']")
    );
    smithEditLink.click();
}
```

## Where Is This Used in Production?
- Page Object classes store all locators as `By` fields or `@FindBy` annotated `WebElement` fields. Each page class owns its locators.
- Teams that follow the "test-id" convention add `data-testid="login-btn"` attributes specifically for test automation — these are stable and independent of visual design. Accessed via `By.cssSelector("[data-testid='login-btn']")`.
- BrowserStack and Selenium Grid run the exact same locator code against different browsers — the locator strategy is browser-agnostic.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Using dynamic IDs as locators**
```java
// WRONG — "btn_12847" changes on every page load
driver.findElement(By.id("btn_12847"));

// CORRECT — use a stable attribute like name, data-testid, or CSS
driver.findElement(By.cssSelector("[data-testid='submit-button']"));
```

**Mistake 2 — Using absolute XPath**
```java
// WRONG — breaks if ANY parent element changes
driver.findElement(By.xpath("/html/body/div[2]/form/div[1]/input"));

// CORRECT — relative XPath tied to a meaningful attribute
driver.findElement(By.xpath("//input[@name='username']"));
```

**Mistake 3 — Using className with compound classes**
```java
// WRONG — "btn btn-primary" is TWO classes; className only handles one
driver.findElement(By.className("btn btn-primary")); // throws InvalidSelectorException

// CORRECT — use cssSelector for compound class matching
driver.findElement(By.cssSelector(".btn.btn-primary"));
```

## How This Connects to Other Topics
Locators are the foundation of **PageFactory** — the `@FindBy` annotation is just a declarative way to specify a `By` locator. **Waits** (explicit waits) use `ExpectedConditions` that take a `By` locator: `ExpectedConditions.visibilityOfElementLocated(By.id("email"))`. Every Selenium interaction (click, sendKeys, getText) requires a located `WebElement`.

## Quick-Reference Cheat Sheet

| Locator | Best for | Reliability |
|---|---|---|
| `By.id()` | Unique stable IDs | Excellent |
| `By.name()` | Form fields with `name` attribute | Good |
| `By.cssSelector()` | General-purpose, compound selectors | Excellent |
| `By.xpath()` | Text-based, sibling/parent navigation | Good (use relative) |
| `By.className()` | Single-class elements | Fair |
| `By.linkText()` | Exact link text | Good |
| `By.partialLinkText()` | Partial link text | Fair |
| `By.tagName()` | Batch operations (get all links) | Poor for unique elements |


═══════════════════════════════════════════════════
TOPIC 41: Selenium — Waits
═══════════════════════════════════════════════════

## What Is It?
A **wait** in Selenium is a mechanism that pauses test execution until a specific condition is met or a timeout expires. Modern web applications are asynchronous — elements load dynamically via AJAX or JavaScript after the page's initial HTML arrives. Without waits, Selenium tries to interact with elements that have not appeared yet, causing `NoSuchElementException` or `ElementNotInteractableException`. Selenium provides three types of waits: **Implicit Wait**, **Explicit Wait**, and **Fluent Wait**.

## Why Does It Exist? (The Problem It Solves)
`Thread.sleep(3000)` is the naive solution — always pause for 3 seconds regardless of whether the element is ready in 200ms or 5 seconds. This makes tests slow and still flaky (what if the network is slow and 3 seconds is not enough?). Selenium waits solve this by polling until the condition is true — the test proceeds the moment the element is ready, making tests both faster and more resilient.

## Where Most People Get Confused
- **Implicit wait affects ALL `findElement()` calls globally.** Once set, every element lookup polls for up to the configured duration. You set it once in setup and it applies everywhere.
- **Explicit wait targets ONE specific condition.** You create a `WebDriverWait` with a timeout and call `.until(ExpectedConditions.xxx)`. It only applies to that one wait call.
- **Mixing implicit and explicit waits causes unpredictable behaviour.** The Selenium documentation explicitly warns against this. Choose one approach per project — explicit wait is recommended.
- **`ExpectedConditions.visibilityOfElementLocated` vs `presenceOfElementLocated`** — "presence" means the element is in the DOM (may be hidden). "visibility" means the element is in the DOM AND visible. Use visibility for elements you intend to click.
- **`StaleElementReferenceException`** — occurs when a reference to a `WebElement` becomes invalid because the DOM was refreshed. The element still exists, but the Java reference is outdated. Re-find the element.
- **Fluent wait** lets you configure polling frequency AND ignore specific exceptions during polling. It is the most flexible but least commonly needed.

## Mental Model / Analogy
Implicit wait is like setting your microwave: "I will wait up to 5 minutes for any food to be ready." It applies globally to everything you put in. Explicit wait is like a chef who checks one specific dish every 500ms: "I will wait until THIS soufflé has risen — check every 500ms, give up after 10 seconds." Fluent wait is the same chef but who also ignores the smoke alarm (ignores exceptions) during the checks.

## Core Mechanics (How It Actually Works)

**Implicit Wait:**
```
Set once → applies globally → Selenium polls DOM every 250ms up to timeout
```

**Explicit Wait:**
```
WebDriverWait + ExpectedConditions → polls every 500ms by default → returns the element when condition is true → throws TimeoutException if condition never becomes true within timeout
```

**Fluent Wait:**
```
FluentWait → configurable polling interval → configurable ignored exceptions → more verbose, more control
```

**Key `ExpectedConditions` methods:**

| Method | Waits until |
|---|---|
| `visibilityOfElementLocated(By)` | Element is in DOM AND visible |
| `presenceOfElementLocated(By)` | Element is in DOM (may be hidden) |
| `elementToBeClickable(By)` | Element is visible AND enabled |
| `invisibilityOfElementLocated(By)` | Element disappears |
| `textToBePresentInElement(element, text)` | Element contains the text |
| `alertIsPresent()` | A JavaScript alert is present |
| `titleIs(text)` | Page title equals text |
| `urlContains(text)` | URL contains text |

## Syntax / API Reference

```java
// 1. Implicit Wait — set once in setup
driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));

// 2. Explicit Wait
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(15));

WebElement element = wait.until(
    ExpectedConditions.visibilityOfElementLocated(By.id("submit-btn"))
);
element.click();

// Explicit wait for clickability
WebElement btn = wait.until(
    ExpectedConditions.elementToBeClickable(By.cssSelector(".submit"))
);

// Explicit wait for text
wait.until(
    ExpectedConditions.textToBePresentInElementLocated(
        By.id("status-msg"), "Upload complete"
    )
);

// 3. Fluent Wait
Wait<WebDriver> fluentWait = new FluentWait<>(driver)
    .withTimeout(Duration.ofSeconds(30))
    .pollingEvery(Duration.ofMillis(500))
    .ignoring(NoSuchElementException.class);

WebElement result = fluentWait.until(
    d -> d.findElement(By.id("search-result"))
);
```

## Real-World Implementation Examples

**Example 1 — Explicit wait for a dynamically loaded confirmation message**

```java
public class CheckoutTest {

    WebDriver driver;
    WebDriverWait wait;

    @BeforeMethod
    public void setup() {
        driver = new ChromeDriver();
        driver.manage().window().maximize();
        // Do NOT set implicit wait — we use explicit wait only
        wait = new WebDriverWait(driver, Duration.ofSeconds(20));
        driver.get("https://shop.example.com/checkout");
    }

    @Test
    public void testPlaceOrder() {
        // Fill form
        driver.findElement(By.id("card-number")).sendKeys("4242424242424242");
        driver.findElement(By.id("expiry")).sendKeys("12/26");
        driver.findElement(By.id("cvv")).sendKeys("123");

        // Click Place Order — triggers async payment processing
        driver.findElement(By.id("place-order-btn")).click();

        // Wait up to 20 seconds for the confirmation message to appear
        WebElement confirmation = wait.until(
            ExpectedConditions.visibilityOfElementLocated(By.id("order-confirmation"))
        );

        Assert.assertTrue(confirmation.getText().contains("Order placed successfully"),
            "Confirmation message not found. Actual: " + confirmation.getText());
    }

    @AfterMethod
    public void tearDown() {
        driver.quit();
    }
}
```

**Example 2 — Fluent wait for a file upload progress indicator**

```java
@Test
public void testFileUploadCompletion() {
    driver.findElement(By.id("file-input")).sendKeys("/path/to/testfile.pdf");
    driver.findElement(By.id("upload-btn")).click();

    // Fluent wait: check every 1 second, ignore NoSuchElementException,
    // wait up to 60 seconds for upload to complete
    Wait<WebDriver> uploadWait = new FluentWait<>(driver)
        .withTimeout(Duration.ofSeconds(60))
        .pollingEvery(Duration.ofSeconds(1))
        .ignoring(NoSuchElementException.class)
        .withMessage("File upload did not complete within 60 seconds");

    String successText = uploadWait.until(d -> {
        WebElement statusEl = d.findElement(By.id("upload-status"));
        String text = statusEl.getText();
        // Return null to keep polling, return non-null to stop
        return text.contains("Upload complete") ? text : null;
    });

    Assert.assertNotNull(successText, "Upload did not complete");
}
```

## Where Is This Used in Production?
- Every production Selenium framework uses explicit waits. The `WebDriverWait` object is typically a field in the `BasePage` class so all page objects can access it.
- Single-Page Applications (React, Angular, Vue) load content asynchronously after the DOM is rendered — explicit waits are mandatory for these frameworks.
- Fluent wait is used in tests that interact with file uploads, video processing, or external API calls that can take variable time.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Using `Thread.sleep()` instead of waits**
```java
// WRONG — always waits 5 full seconds, even if element appears in 200ms
Thread.sleep(5000);
driver.findElement(By.id("result")).click();

// CORRECT — waits only as long as needed, up to 10 seconds
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
wait.until(ExpectedConditions.elementToBeClickable(By.id("result"))).click();
```

**Mistake 2 — Mixing implicit and explicit waits**
```java
// WRONG — unpredictable timeout behaviour
driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10)); // implicit
WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(5)); // explicit
// These interact unpredictably — stick to one

// CORRECT — use explicit wait throughout, remove implicit wait
```

**Mistake 3 — Waiting for presence when you need visibility**
```java
// WRONG — element may be in DOM but hidden (display:none)
wait.until(ExpectedConditions.presenceOfElementLocated(By.id("modal")));
modal.click(); // ElementNotInteractableException — element is hidden

// CORRECT — wait until visible and clickable
wait.until(ExpectedConditions.elementToBeClickable(By.id("modal"))).click();
```

## How This Connects to Other Topics
Waits are used directly inside **Page Object** classes — `BasePage` typically exposes a `waitForElement(By locator)` utility method that all page objects call. **Cucumber Hooks** use waits in the `@Before` setup — waiting for the page to fully load before the first step executes. Waits connect to **Fluent Interface** design patterns where `WebDriverWait.until()` accepts a lambda (connecting to **Functional Interfaces** from Topic 20).

## Quick-Reference Cheat Sheet

| Wait Type | When to Use | Set Where |
|---|---|---|
| Implicit | Simple projects, all elements load slowly | `@BeforeMethod` once |
| Explicit | Specific dynamic elements, AJAX-loaded content | At each interaction point |
| Fluent | Variable-time operations (uploads, processing) | At each slow operation |
| `Thread.sleep()` | Never in production tests | Never |

| `ExpectedConditions` | Use For |
|---|---|
| `visibilityOfElementLocated` | Clicking, reading text |
| `presenceOfElementLocated` | Checking DOM existence (not interaction) |
| `elementToBeClickable` | Button, link clicks |
| `invisibilityOfElementLocated` | Waiting for spinner/loader to disappear |
| `alertIsPresent` | JS alert handling |


═══════════════════════════════════════════════════
TOPIC 42: Selenium — Screenshots and PageFactory
═══════════════════════════════════════════════════

## What Is It?
**Screenshots** in Selenium capture the current state of the browser window as an image file. They are invaluable for debugging failed tests — instead of guessing what the browser looked like when a test failed, you have a visual record. **PageFactory** is a Selenium utility class that implements the Page Object Model pattern more concisely. Instead of calling `driver.findElement(By.id("email"))` at the moment of use, you annotate a `WebElement` field with `@FindBy(id = "email")` and PageFactory initialises all annotated elements when the page object is constructed.

## Why Does It Exist? (The Problem It Solves)
Without screenshots, a test failure in a CI pipeline shows you a stack trace but not what the browser was showing. Screenshots bridge that gap — they are the visual evidence of a failure. Without PageFactory, every page object method calls `driver.findElement()` inline, scattering locator definitions throughout the class. PageFactory centralises all locators as annotated fields at the top of the class — you see the entire element inventory at a glance.

## Where Most People Get Confused
- **`TakesScreenshot` is an interface** that `WebDriver` implementations (ChromeDriver, FirefoxDriver) implement. You must cast: `TakesScreenshot ts = (TakesScreenshot) driver;`
- **`OutputType.FILE` vs `OutputType.BYTES` vs `OutputType.BASE64`** — `FILE` returns a temp file you copy to your target location. `BYTES` returns raw `byte[]` (used in Cucumber/Extent for embedding). `BASE64` returns a Base64 string (used in HTML reports).
- **PageFactory's `@FindBy` is lazy** — elements are NOT found when `initElements` is called. They are found the first time you USE the field. This means `StaleElementReferenceException` is possible if the DOM changes between calls.
- **`@FindBys` vs `@FindAll`** — `@FindBys` applies multiple criteria with AND logic (element must match all). `@FindAll` applies with OR logic (element matches any).
- **PageFactory vs manual `By` fields** — They produce the same result. PageFactory is more concise but hides the `By` type. Manual `By` fields give you more explicit control (e.g., you can pass the `By` object to a wait utility).

## Mental Model / Analogy
Screenshots are like a security camera in your test lab — when something goes wrong, you rewind the tape to see the exact moment of failure. PageFactory is like a pre-stocked toolbox at the top of each workbench — all your tools (WebElements) are labelled and ready. Without it, you rummage through a pile of tools each time you need one.

## Core Mechanics (How It Actually Works)

**Screenshot mechanism:**
```
TakesScreenshot → captureScreenshotAs(OutputType) → returns image data → save/attach to report
```

**PageFactory mechanism:**
```
PageFactory.initElements(driver, this) → scans class for @FindBy fields →
wraps each field in a Proxy → when field is accessed → calls driver.findElement(locator)
```

Because PageFactory uses a proxy, the actual `findElement` call happens on first field access, not at construction time. This is why it is called "lazy initialisation."

## Syntax / API Reference

```java
// Screenshot — save to file
TakesScreenshot ts = (TakesScreenshot) driver;
File srcFile = ts.getScreenshotAs(OutputType.FILE);
File destFile = new File("target/screenshots/failure_" + System.currentTimeMillis() + ".png");
FileUtils.copyFile(srcFile, destFile);  // Apache Commons IO

// Screenshot — capture bytes for Cucumber/Extent report embedding
byte[] screenshotBytes = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);

// PageFactory page object
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;

public class LoginPage {

    @FindBy(id = "username")
    private WebElement usernameField;

    @FindBy(id = "password")
    private WebElement passwordField;

    @FindBy(css = "button[type='submit']")
    private WebElement loginButton;

    @FindBy(css = ".flash.success")
    private WebElement successMessage;

    // Constructor — MUST call initElements to activate @FindBy
    public LoginPage(WebDriver driver) {
        PageFactory.initElements(driver, this);
    }

    public void enterUsername(String username) {
        usernameField.clear();
        usernameField.sendKeys(username);
    }

    public void enterPassword(String password) {
        passwordField.sendKeys(password);
    }

    public void clickLogin() {
        loginButton.click();
    }

    public boolean isSuccessMessageDisplayed() {
        return successMessage.isDisplayed();
    }
}
```

## Real-World Implementation Examples

**Example 1 — Automatic screenshot on test failure using TestNG Listener**

```java
// ScreenshotListener.java
import org.testng.ITestListener;
import org.testng.ITestResult;
import org.apache.commons.io.FileUtils;

public class ScreenshotListener implements ITestListener {

    @Override
    public void onTestFailure(ITestResult result) {
        Object testInstance = result.getInstance();

        // Retrieve the WebDriver from the test class via reflection or a shared DriverManager
        WebDriver driver = DriverManager.getDriver();
        if (driver == null) return;

        // Capture screenshot
        TakesScreenshot ts = (TakesScreenshot) driver;
        File src = ts.getScreenshotAs(OutputType.FILE);

        // Build filename from test name and timestamp
        String testName = result.getName();
        long timestamp  = System.currentTimeMillis();
        String destPath = "target/screenshots/" + testName + "_" + timestamp + ".png";

        try {
            FileUtils.copyFile(src, new File(destPath));
            System.out.println("[Screenshot saved] " + destPath);
        } catch (IOException e) {
            System.err.println("Failed to save screenshot: " + e.getMessage());
        }
    }
}

// Register in testng.xml or with @Listeners annotation
// testng.xml:
// <listeners>
//   <listener class-name="com.example.listeners.ScreenshotListener"/>
// </listeners>
```

**Example 2 — PageFactory-based Login Page with full test**

```java
// Test class
public class LoginPageTest {

    WebDriver driver;
    LoginPage loginPage;

    @BeforeMethod
    public void setup() {
        driver = new ChromeDriver();
        driver.manage().window().maximize();
        driver.get("https://the-internet.herokuapp.com/login");
        loginPage = new LoginPage(driver); // PageFactory initialises all @FindBy elements
    }

    @Test
    public void testValidLogin() {
        loginPage.enterUsername("tomsmith");
        loginPage.enterPassword("SuperSecretPassword!");
        loginPage.clickLogin();

        Assert.assertTrue(loginPage.isSuccessMessageDisplayed(),
            "Login success message was not displayed");
    }

    @Test
    public void testInvalidLogin() {
        loginPage.enterUsername("wronguser");
        loginPage.enterPassword("wrongpass");
        loginPage.clickLogin();

        // Screenshot captured automatically by ScreenshotListener if this assertion fails
        Assert.assertTrue(loginPage.isErrorMessageDisplayed(),
            "Error message should appear for invalid credentials");
    }

    @AfterMethod
    public void tearDown() {
        driver.quit();
    }
}
```

## Where Is This Used in Production?
- Screenshot on failure is a non-negotiable feature of every enterprise Selenium framework. It is attached to Extent Reports or Allure Reports so the tester can review failures visually.
- Cucumber Hooks use `scenario.attach(bytes, "image/png", "screenshot")` to embed screenshots directly into the HTML Cucumber report.
- PageFactory is used in POM frameworks at companies where junior developers join the team — the `@FindBy` style is easier to read for new team members than `driver.findElement(By.xxx)` calls scattered throughout methods.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Forgetting to call `PageFactory.initElements()` in the constructor**
```java
// WRONG — @FindBy fields are null, NullPointerException when used
public class LoginPage {
    @FindBy(id = "username")
    private WebElement usernameField;

    public LoginPage(WebDriver driver) {
        // forgot initElements!
    }
}

// CORRECT
public LoginPage(WebDriver driver) {
    PageFactory.initElements(driver, this);  // activate all @FindBy annotations
}
```

**Mistake 2 — Saving screenshots to the wrong directory (not created yet)**
```java
// WRONG — "target/screenshots" does not exist → IOException
FileUtils.copyFile(src, new File("target/screenshots/test.png"));

// CORRECT — create directory first
File dir = new File("target/screenshots");
dir.mkdirs();  // creates directory and all parents if needed
FileUtils.copyFile(src, new File(dir, "test.png"));
```

**Mistake 3 — Using PageFactory with explicit waits incorrectly**
```java
// WRONG — passing @FindBy WebElement to ExpectedConditions.visibilityOf()
// can cause StaleElementReferenceException on re-evaluation
wait.until(ExpectedConditions.visibilityOf(loginButton)); // may fail intermittently

// CORRECT — pass the By locator to the wait, not the element proxy
wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector("button[type='submit']")));
```

## How This Connects to Other Topics
Screenshots connect directly to **TestNG Listeners** (Topic 29) — the `onTestFailure` callback is the standard hook for screenshot capture. PageFactory is the implementation of **Page Object Model** — it is not a separate pattern but a technical tool within POM. The `@FindBy` annotation connects to **Locating Strategies** (Topic 40) since every `@FindBy` is just a declarative form of a `By` locator.

## Quick-Reference Cheat Sheet

| Task | Code |
|---|---|
| Screenshot to file | `ts.getScreenshotAs(OutputType.FILE)` |
| Screenshot to bytes | `ts.getScreenshotAs(OutputType.BYTES)` |
| Screenshot to Base64 | `ts.getScreenshotAs(OutputType.BASE64)` |
| Copy file to destination | `FileUtils.copyFile(src, dest)` |
| Create directory | `new File("path").mkdirs()` |
| PageFactory init | `PageFactory.initElements(driver, this)` |
| `@FindBy` by id | `@FindBy(id = "myId")` |
| `@FindBy` by CSS | `@FindBy(css = ".myClass")` |
| `@FindBy` by XPath | `@FindBy(xpath = "//button[text()='Submit']")` |
| Multiple `@FindBy` (AND) | `@FindBys({@FindBy(css=".form"), @FindBy(id="btn")})` |


═══════════════════════════════════════════════════
TOPIC 43: Cucumber — Background, DataTable, Scenario Outline, and Examples
═══════════════════════════════════════════════════

## What Is It?
These are four Gherkin keywords that eliminate repetition in your feature files and enable data-driven testing without writing multiple near-identical scenarios. **Background** is a set of Given steps that run before every scenario in a feature file — like a `@BeforeMethod` at the Gherkin level. **DataTable** passes a structured table of data into a single step. **Scenario Outline** is a scenario template with placeholders. **Examples** is the table of concrete values that fills those placeholders — together they produce one test execution per row in the Examples table.

## Why Does It Exist? (The Problem It Solves)
Without Background, you repeat the same "Given the user is logged in" step at the top of every scenario in the file. If the step changes, you update it in 20 places. Without Scenario Outline + Examples, you write three separate nearly-identical scenarios just to test login with three different email/password combinations. These keywords make feature files DRY (Don't Repeat Yourself) and readable.

## Where Most People Get Confused
- **Background runs before EVERY scenario in the file**, not just the first one. There is no way to apply Background to only some scenarios — use Tags + Hooks for that.
- **DataTable vs Examples** — DataTable passes multiple rows of data into ONE step of ONE scenario. Examples drives an entire scenario template with different data sets per row, producing multiple scenario executions.
- **`<placeholder>` syntax in Scenario Outline** — placeholders use angle brackets: `<email>`, `<password>`. They must match column headers in the Examples table exactly (case-sensitive).
- **Scenario Outline without Examples is a compile error** — you must always provide an Examples table.
- **Background steps appear in reports as if they are part of each scenario.** This is intentional — it shows the full context of each test in the report.

## Mental Model / Analogy
**Background** is the daily briefing at a police precinct — before every detective goes on their case (scenario), they all attend the same morning briefing (Background steps). **Scenario Outline + Examples** is like a cookie cutter (the template) and cookie dough rolled out with different flavours (Examples rows) — each flavour produces the same cookie shape but with different ingredients. **DataTable** is like handing the detective a list of suspects to investigate within ONE case — all data is processed in that single scenario.

## Core Mechanics (How It Actually Works)

**Background execution order:**
```
Background Step 1 → Background Step 2 → [Scenario 1 Steps]
Background Step 1 → Background Step 2 → [Scenario 2 Steps]
```

**Scenario Outline expansion:**

Given an Examples table with 3 rows, Cucumber generates 3 separate test executions, each substituting the row values into the `<placeholder>` positions.

**Java step definition for DataTable — two common forms:**

```java
// Form 1 — List of Maps (each row is Map<header, value>)
@When("the following users are created:")
public void createUsers(DataTable dataTable) {
    List<Map<String, String>> rows = dataTable.asMaps(String.class, String.class);
    for (Map<String, String> row : rows) {
        String name  = row.get("name");
        String email = row.get("email");
        // create user...
    }
}

// Form 2 — List of Lists (raw 2D grid including headers)
@When("the table contains:")
public void processTable(DataTable dataTable) {
    List<List<String>> cells = dataTable.asLists(String.class);
    // cells.get(0) = ["name", "email"]  (header row)
    // cells.get(1) = ["Alice", "alice@example.com"]
}
```

## Syntax / API Reference

```gherkin
Feature: User Registration

  Background:
    Given the registration page is open
    And the user has accepted the terms

  Scenario: Register with valid data
    When the user enters name "Alice" and email "alice@example.com"
    Then the account is created

  Scenario: Register with existing email
    When the user enters name "Bob" and email "existing@example.com"
    Then an error "Email already in use" is shown

  # DataTable — one scenario, multiple rows of input
  Scenario: Register multiple users via admin
    When the admin creates the following users:
      | name    | email                  | role  |
      | Alice   | alice@example.com      | user  |
      | Bob     | bob@example.com        | admin |
      | Carol   | carol@example.com      | user  |
    Then 3 users should exist in the database

  # Scenario Outline — one template, multiple executions
  Scenario Outline: Login with different credentials
    When the user enters email "<email>" and password "<password>"
    Then the result should be "<result>"

    Examples:
      | email                    | password        | result  |
      | valid@example.com        | correctpass     | success |
      | valid@example.com        | wrongpass       | failure |
      | notexist@example.com     | anypass         | failure |
```

## Real-World Implementation Examples

**Example 1 — Background for shared login setup**

```gherkin
# orders.feature
Feature: Order Management

  Background:
    Given the user "admin@example.com" is logged in
    And the orders dashboard is displayed

  Scenario: View pending orders
    When the user clicks "Pending Orders" tab
    Then the list shows 5 pending orders

  Scenario: Cancel an order
    When the user selects order "ORD-1042"
    And clicks "Cancel Order"
    Then the order status changes to "Cancelled"
```

```java
// Step definition for Background step
@Given("the user {string} is logged in")
public void userIsLoggedIn(String email) {
    loginPage.enterEmail(email);
    loginPage.enterPassword(configReader.getPassword(email));
    loginPage.clickLogin();
    wait.until(ExpectedConditions.visibilityOfElementLocated(By.id("dashboard")));
}
```

**Example 2 — Scenario Outline for form validation**

```gherkin
Scenario Outline: Password validation rules
  Given the user is on the registration page
  When they enter password "<password>"
  Then the validation message should be "<message>"

  Examples:
    | password    | message                                      |
    | abc         | Password must be at least 8 characters       |
    | abcdefgh    | Password must contain at least one number    |
    | abcdefg1    | Password must contain at least one uppercase |
    | Abcdefg1    | Password is valid                            |
```

```java
@When("they enter password {string}")
public void enterPassword(String password) {
    registrationPage.enterPassword(password);
}

@Then("the validation message should be {string}")
public void validateMessage(String expectedMessage) {
    String actualMessage = registrationPage.getValidationMessage();
    Assert.assertEquals(actualMessage, expectedMessage,
        "Validation message mismatch for entered password");
}
```

This generates 4 separate test executions from one template — one per row in the Examples table.

## Where Is This Used in Production?
- E-commerce regression suites use Scenario Outline to test checkout flows with different payment methods (credit card, PayPal, bank transfer) — one template, multiple executions.
- API testing with Cucumber uses DataTable to POST multiple records and assert them all in one scenario — avoids 10 near-identical scenarios.
- Background is used in every feature file that has a login pre-condition — it is the most universally applied Cucumber feature in production frameworks.

## Common Mistakes & How to Avoid Them

**Mistake 1 — Placeholder name mismatch between Scenario Outline and Examples**
```gherkin
# WRONG — placeholder "Email" (capital E) does not match column "email" (lowercase)
Scenario Outline: Test login
  When user enters "<Email>"
  Examples:
    | email |
    | a@b.c |

# CORRECT — exact case match
Scenario Outline: Test login
  When user enters "<email>"
  Examples:
    | email |
    | a@b.c |
```

**Mistake 2 — Using Background for steps that should not apply to all scenarios**
```
# WRONG — Background applies to EVERY scenario; if one scenario must start logged OUT, Background breaks it

# CORRECT — use Tags + Hooks: @Before("@requires-login") for scenarios that need login
```

**Mistake 3 — Calling `dataTable.asMaps()` on a headerless table**
```java
// WRONG — table has no header row; asMaps() requires headers
| Alice | alice@example.com |
| Bob   | bob@example.com   |

// CORRECT — either add headers or use asLists()
| name  | email             |
| Alice | alice@example.com |
```

## How This Connects to Other Topics
Background is the Gherkin-level equivalent of **Cucumber Hooks** — both provide setup, but Background is readable in the feature file while Hooks are Java code. Scenario Outline + Examples is the Cucumber answer to **TestNG DataProvider** — same concept (data-driven testing) in different frameworks. DataTable is used alongside **REST Assured POJO serialisation** — the table rows are often converted to objects and sent as POST bodies.

## Quick-Reference Cheat Sheet

| Keyword | Purpose | Java handling |
|---|---|---|
| `Background` | Shared Given steps before every scenario | Same step defs as normal |
| `DataTable` | Multi-row data into one step | `dataTable.asMaps()` or `.asLists()` |
| `Scenario Outline` | Template scenario with `<placeholders>` | Same step defs with `{string}` params |
| `Examples` | Data rows for Scenario Outline | One execution per row |
| `<placeholder>` | Variable in Scenario Outline | Maps to column header in Examples |
