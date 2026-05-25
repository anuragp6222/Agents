package DecoratorPattern;

public abstract class CoffeeDecorator implements Coffee{

    protected Coffee decoratedCoffee;

    public CoffeeDecorator (Coffee coffee){
        this.decoratedCoffee = coffee;
    }

    @Override
    public int getcost() {
        return decoratedCoffee.getcost();
    }

    @Override
    public String getDescription() {
        return decoratedCoffee.getDescription();
    }
    
    
}
