package DecoratorPattern;

public class SimpleCoffee implements Coffee{

    @Override
    public int getcost() {
        return 100;
    }

    @Override
    public String getDescription() {
        return "Simple Coffee";
    }
    
}
