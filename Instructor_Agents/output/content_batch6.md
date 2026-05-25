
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
