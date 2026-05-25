package BuilderPattern;

public class App {
    public static void main(String[] args) {
        MealBuilder builder = new MealBuilder();
        Meal meal = builder.addBurger("Veg").addFries("Small").addDrink("Juice").addDessert("None").build();

        meal.showItems();
    }
}
