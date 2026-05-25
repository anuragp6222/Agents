package AbstractFactory;

public class LegacyChair implements Chair{

    @Override
    public void sit() {
        System.out.println("Sitting on Vintage Chair");
    }
    
}
