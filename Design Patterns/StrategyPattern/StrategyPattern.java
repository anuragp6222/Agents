package StrategyPattern;

/* 
Without Strategy

class PaymentService {
    public void pay(String type) {
        if (type.equals("UPI")) {
            // UPI logic
        } else if (type.equals("CARD")) {
            // Card logic
        } else if (type.equals("NETBANKING")) {
            // Net banking logic
        }
    }
}

Too many if-else

Hard to extend

Violates Open/Closed Principle ❌


With Strategy

class UpiPayment implements PaymentStrategy {
    public void pay(int amount) {
        System.out.println("Paid via UPI: " + amount);
    }
}

class CardPayment implements PaymentStrategy {
    public void pay(int amount) {
        System.out.println("Paid via Card: " + amount);
    }
}

class PaymentContext {
    private PaymentStrategy strategy;

    public void setStrategy(PaymentStrategy strategy) {
        this.strategy = strategy;
    }

    public void makePayment(int amount) {
        strategy.pay(amount);
    }
}

public class Main {
    public static void main(String[] args) {

        PaymentContext context = new PaymentContext();

        context.setStrategy(new UpiPayment());
        context.makePayment(1000);

        context.setStrategy(new CardPayment());
        context.makePayment(2000);
    }
}

*/
public class StrategyPattern {
    private PaymentStrategy paymentStrategy;

    public void setPaymentStrategy(PaymentStrategy paymentStrategy){
        this.paymentStrategy = paymentStrategy;
    }

    public void checkout(int amount){
        paymentStrategy.pay(amount);
    }
    
}
