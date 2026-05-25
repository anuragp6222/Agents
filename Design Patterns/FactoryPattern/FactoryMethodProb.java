package FactoryPattern;

public class FactoryMethodProb {
    /*
     public void sendNotification(String type) {
        if (type.equals("EMAIL")) {
            EmailNotification email = new EmailNotification();
            email.send();
        } else if (type.equals("SMS")) {
            SmsNotification sms = new SmsNotification();
            sms.send();
        }
    }

❌ Hard to add new type (e.g., Push Notification)
❌ Violates Open/Closed Principle
❌ Object creation logic mixed with business logic
    */
}
