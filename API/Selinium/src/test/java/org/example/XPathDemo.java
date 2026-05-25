package org.example;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.chrome.ChromeDriver;
import org.testng.annotations.BeforeClass;
import org.testng.annotations.Test;

public class XPathDemo {

    WebDriver driver;

    @BeforeClass
    public void setUp(){
        driver = new ChromeDriver();
        driver.get("https://the-internet.herokuapp.com/checkboxes");
        driver.manage().window().fullscreen();
    }

    @Test
    public void checkTestBox(){
        WebElement checkBox1 = driver.findElement(By.xpath("//*[@id='checkboxes']/input[1]"));
        WebElement checkBox2 = driver.findElement(By.xpath("//*[@id='checkboxes']/input[2]"));

        if (checkBox1.isSelected()){
            System.out.println("CheckBox 1 is selected");
        } else if (checkBox2.isSelected()) {
            System.out.println("Checkbox 2 is selected");
        }else {
//            sout
        }

    }
}
