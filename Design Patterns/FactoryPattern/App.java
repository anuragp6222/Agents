package FactoryPattern;

public class App {
    public static void main(String[] args) {
        Notification notification = NotificationFactory.createNotification("EMAIL");

        notification.send();
    }
}
