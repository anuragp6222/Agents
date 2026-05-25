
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
