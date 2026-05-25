package FactoryPattern;

public class NotificationFactory {
    public static Notification createNotification(String type){
        if (type.equalsIgnoreCase("EMAIL")) {
            return new EmailNotification();
        }
        else if (type.equalsIgnoreCase(type)) {
            return new SmsNotification();
        }
        throw new IllegalArgumentException();
    }
}
