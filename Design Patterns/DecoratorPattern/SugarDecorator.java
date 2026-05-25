package DecoratorPattern;

public class SugarDecorator extends CoffeeDecorator{

    public SugarDecorator(Coffee coffee) {
        super(coffee);
    }

    public String getDescripption(){
        return decoratedCoffee.getDescription()+", Sugar";
    }

    public int getCost(){
        return decoratedCoffee.getcost()+10;
    }
    
}
