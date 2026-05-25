package org.example;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.testng.annotations.BeforeTest;
import org.testng.annotations.Test;

import java.time.Duration;

public class CssSelectorDemo {
    WebDriver driver;
    String username;
    String password;

    @BeforeTest
    public void setup(){
        driver = new ChromeDriver();
        driver.get("https://the-internet.herokuapp.com/login");
        username = driver.findElement(By.cssSelector("#content > div > h4 > em:nth-child(1) ")).getText();
        password = driver.findElement(By.cssSelector("#content > div > h4 > em:nth-child(2)")).getText();
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
    }

    @Test
    public void pageDetail(){
        String pageTitle = driver.getTitle();
        System.out.println("You Are on Page: " + pageTitle);

        String url = driver.getCurrentUrl();
        System.out.println("And Page Url Is: " + url);
    }

    @Test
    public void testLogin(){

        driver.findElement(By.cssSelector("input#username")).sendKeys(username);
        driver.findElement(By.cssSelector("input#password")).sendKeys(password);

        driver.findElement(By.cssSelector("#login > button > i")).click();

        String successMessage = driver.findElement(By.cssSelector("#flash")).getText();
        System.out.println(successMessage);


    }

    @Test(dependsOnMethods = "testLogin")
    public  void logout(){
        if(driver.findElement(By.cssSelector("#content > div > a > i")).isDisplayed()){
            driver.findElement(By.cssSelector("#content > div > a ")).click();
        }else {
            System.out.println("Not Logged In...");
        }

    }
}
