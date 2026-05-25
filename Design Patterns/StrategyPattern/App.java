package StrategyPattern;

public class App {
    public static void main(String[] args) {
        StrategyPattern st = new StrategyPattern();
        st.setPaymentStrategy(new PaypalPayment("anurag@gmail.com"));
        st.checkout(1000);
    }
}
