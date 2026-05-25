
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
