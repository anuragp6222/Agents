package BuilderPattern;

/*
 
 >>>>Without Builder<<<<
 class User {
    String name;
    int age;
    String email;
    String phone;

    public User(String name, int age, String email, String phone) {
        this.name = name;
        this.age = age;
        this.email = email;
        this.phone = phone;
    }
}

>>>>>Problem<<<<<

❌ Hard to read
❌ Order matters
❌ Too many nulls
❌ Error-prone


With Builder Pattern

class User {

    private String name;
    private int age;
    private String email;
    private String phone;

    // Private constructor
    private User(Builder builder) {
        this.name = builder.name;
        this.age = builder.age;
        this.email = builder.email;
        this.phone = builder.phone;
    }

    // Static inner Builder class
    
    public static class Builder {
        private String name;

        private int age;
        private String email;
        private String phone;

        public Builder(String name, int age) {
            this.name = name;
            this.age = age;
        }

        public Builder email(String email) {
            this.email = email;
            return this;
        }

        public Builder phone(String phone) {
            this.phone = phone;
            return this;
        }

        public User build() {
            return new User(this);
        }
    }
}

*/
public class MealBuilder {
    private Meal meal;

    public MealBuilder(){
        meal = new Meal();
    }

    public MealBuilder addBurger(String type) {

        meal.setBurger(type + "Burger");
        return this;
    }

    public MealBuilder addFries(String size){
        meal.setFries(size + " Fries ");
        return this;
    }

    public MealBuilder addDrink(String drink) {
        meal.setDrink(drink);
        return this;
    }

    public MealBuilder addDessert(String dessert) {
        meal.setDessert(dessert);
        return this;
    }

    //This is or Meal Type
    public Meal build(){
        return meal;
    }

}
