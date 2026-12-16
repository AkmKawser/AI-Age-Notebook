# 2. Model-View-ViewModel (MVVM)

**In one line:** MVVM splits a screen into data and rules, what the user sees, and a middle object that holds the screen's state and stays in step with the screen automatically.

## Where does MVVM fit in system design?

MVVM organises the code of the user interface inside one client application, such as a mobile, desktop or browser application. It belongs to level 3.

| Design level | What you decide there | Examples |
|---|---|---|
| 1. Requirements | What the system must do | Pay for an order from a phone |
| 2. High-level design | Which applications and servers exist | Mobile app, web app, payment service |
| 3. Application architecture (you are here) | How the code inside one application is organised | MVVM, MVC, MVP |
| 4. Low-level design | How single classes work together | Observer, Command |

Level 3 decisions come after level 2 and before level 4. First the team decides that there will be a phone application and a payment service. Then it decides that each phone screen will have a View and a ViewModel. Only after that does anyone design the individual classes. MVVM says nothing about servers, databases or traffic.

## Where will you use MVVM as a software engineer?

You meet MVVM when you build screens that change often while the user is looking at them, such as forms, carts and dashboards.

| Technology | Platform | What plays the ViewModel |
|---|---|---|
| WPF and .NET MAUI | Desktop and mobile, C# | A class that implements INotifyPropertyChanged |
| Android Jetpack | Android, Kotlin or Java | The ViewModel class with StateFlow or LiveData |
| SwiftUI | Apple devices, Swift | An observable object the view watches |
| Vue.js | Web, JavaScript | The component's reactive state and functions |
| Knockout.js | Web, JavaScript | An object with observable properties |

**How to recognise it in a project:** look for class names ending in ViewModel and for screen markup that refers to their properties.

**Where it is usually not the main choice:** a server that only returns pages or JSON has no live screen to keep in step, so MVC or layers fit better.

**A typical working day:** you receive a task such as "show the delivery charge on the cart screen". You add the charge rule to the Model, add a deliveryCharge property to the ViewModel, and bind one label to it in the View. Each change has an obvious home, which is the practical value of the pattern.

**Reviewing code:** if you see a ViewModel that imports a button or a text box type, or markup that multiplies prices, you have found a boundary that is being broken.

## Before you start: the basics

- **Screen state:** everything the screen currently shows, such as the typed name, a total or a loading spinner.
- **Property:** a named value on an object, such as total.
- **Observable:** a value that tells its listeners when it changes.
- **Data binding:** a declared link between a screen element and a property, so that a change on one side appears on the other.
- **Command:** an action the screen can trigger, such as Submit.

**How these terms connect:** a property holds a piece of screen state. If the property is observable, it can announce changes. Data binding listens to that announcement and updates the screen. A command carries an action the other way, from the screen to the code. These four ideas are the whole machinery of MVVM.

**A tiny example:** the quantity property holds 2. The label is bound to it, so the label shows 2. The code sets quantity to 5. The property announces the change, and the label shows 5 although no code mentioned the label.

## What MVVM means

MVVM stands for Model, View, ViewModel. The Model holds the data and business rules. The View is the screen. The ViewModel is a model of the screen: it holds what the screen should show and what the user can do, written without any reference to buttons or text boxes.

John Gossman of Microsoft described the pattern in 2005 for WPF. It builds on the Presentation Model idea described by Martin Fowler.

**Why a separate model of the screen:** business data rarely matches what a screen needs. An order may store a price as a number and a status as a code, while the screen needs formatted text, a flag that disables the Pay button, and a spinner flag. If the View works these out, logic hides in markup. If the Model works them out, business code starts caring about screens. The ViewModel is the place for exactly this translation.

**What it is not:** MVVM is not a library and not a framework. It is an agreement about where code goes. A framework with binding makes the agreement cheap to follow.

## The problem it solves

Imagine a checkout screen with a quantity box, a total label and a Pay button. Without binding, you write code that reads the box, calculates the total, writes the label, and enables or disables the button.

Each new element adds more copying code. Sooner or later one path forgets to update one label, and the screen shows a total that is not true. The code is also hard to test, because every check needs a real screen.

With MVVM you declare once that the label shows the total property. When the quantity changes, the total changes, and the screen follows without any copying code from you.

**Following the bug:** suppose the cart screen shows the quantity in three places: the item row, the summary and the badge on the cart icon. With manual copying, the code that handles the plus button must update all three. Later someone adds a minus button and updates only two. No error appears. The user simply sees two different quantities and stops trusting the shop. With binding, all three places read one property, so they cannot disagree.

**The general idea:** keep one source of truth for each fact, and let everything visible be derived from it.

## Real-life analogy

Think of a spreadsheet with a formula.

| Spreadsheet | MVVM |
|---|---|
| The raw numbers you stored | Model |
| The cells you look at and type into | View |
| The formulas that prepare what the cells show | ViewModel |
| Automatic recalculation | Data binding |

## The three parts

| Part | Its job | It must not |
|---|---|---|
| Model | Holds data and business rules | Know about screens |
| View | Shows state and passes on user actions | Calculate business results |
| ViewModel | Holds screen state and commands | Hold a reference to the View |

![The three parts Architecture Diagram](images/01-the-three-parts.svg)

---

**Model:** the same kind of model as in MVC. It could calculate a price, check stock or save an order, and it works with no screen at all.

**View:** markup and layout. A good View is thin: it says which property goes where and which command a button runs.

**ViewModel:** it turns model data into what this screen needs, for example the number 1250 into the text Total: 1250 taka. It also remembers screen-only facts, such as whether payment is in progress.

**Inside the Model:** the Model usually contains entities such as Order, rules such as a maximum quantity, and the code that talks to a server or database, often through a repository. It should be usable from a command line test with no user interface at all.

**Inside the View:** the View may contain layout, styles, animations and purely visual behaviour such as moving the cursor to a field. A useful question is: would this code still be needed if the screen looked completely different? If yes, it probably does not belong in the View.

**Inside the ViewModel:** typical members are input properties (quantity), calculated properties (total), status properties (isPaying, errorMessage) and commands (pay, cancel). It receives the Model objects it needs, instead of creating them itself, so that a test can pass in a fake one.

**The direction rule:** dependencies point from View to ViewModel to Model. Information still flows back, but through notifications and return values, not through a reference to the layer above. This is why you can replace the View without touching the other two.

## How the parts cooperate

The View knows the ViewModel, the ViewModel knows the Model, and nothing points back. The ViewModel does not call the View. It only changes its own properties, and the binding system notices.

Example: the user changes the quantity and presses Pay.

1. The user types 3 in the quantity box.
2. Binding copies 3 into the quantity property.
3. The total is recalculated and the label updates.
4. The user presses Pay, which runs the pay command.
5. The ViewModel asks the Model to place the order.
6. The ViewModel sets the status property, and the screen shows it.

![How the parts cooperate Architecture Diagram](images/02-how-the-parts-cooperate.svg)

---

**What can go wrong along the way:** the user may type letters into the quantity box, press Pay twice, or leave the screen before the server answers. The ViewModel should validate the value before using it, disable the command while a payment is running, and ignore or cancel a result that arrives after the screen is gone.

**Why a flag matters:** an isPaying property set to true before the call and false after it can be bound to the button's disabled state. That one property prevents double payment from the screen and also drives the spinner. The server must still protect itself against duplicate requests.

## What happens inside the framework

When the screen is created, the framework reads each binding and subscribes to the property behind it. When a property changes, it announces the change, and the framework updates only the screen elements subscribed to it. In the other direction, the framework listens to input events and writes the new value into the property.

You do not write this plumbing. That is the benefit, and also why a broken binding can be hard to trace.

**Step 1, tracking:** while the framework draws the screen or calculates a computed value, it records which observable values were read. Vue does this by intercepting property reads. This record is the list of dependencies.

**Step 2, notifying:** when one of those values is written, the framework looks up everything that read it and marks it as out of date.

**Step 3, updating:** Vue does not redraw immediately after every single write. It collects changes and updates the screen shortly afterwards, so three writes in a row cause one screen update. A test that checks the screen right away must wait for that update.

**In other platforms:** WPF relies on the INotifyPropertyChanged interface: the object raises a PropertyChanged event with the property's name, and the binding reads the new value. Android code typically exposes StateFlow or LiveData that the screen observes. The mechanism differs, but the idea of subscribe and notify is the same.

## See it in code

A shortened Vue 3 component. It has not been run here, and placeOrder stands for your model code.

```html
<script setup>
import { ref, computed } from 'vue'
import { placeOrder } from './order-model'

const quantity = ref(1)
const status = ref('')
const total = computed(() => quantity.value * 450)

async function pay() {
  status.value = 'Paying...'
  const ok = await placeOrder(quantity.value)
  status.value = ok ? 'Order placed' : 'Payment failed'
}
</script>

<template>
  <input type="number" v-model.number="quantity">
  <p>Total: {{ total }} taka</p>
  <button @click="pay">Pay</button>
  <p>{{ status }}</p>
</template>
```

The script part is the ViewModel and the template is the View. The ref function makes a value observable. The computed function builds a value that follows others. The v-model attribute is two-way binding between the box and quantity. The click attribute connects the button to the pay command. Notice that no line searches for a label and writes into it.

**Line by line, the imports:** the first line brings in ref and computed from Vue. The second brings in placeOrder, which belongs to the Model side.

**The state:** quantity starts at 1 and status starts as empty text. Inside the script you read and write them through .value. In the template Vue unwraps them for you, so you write quantity without .value.

**The calculated value:** total depends on quantity. It is recalculated only when quantity has changed and someone reads total again. The number 450 is a price written directly here to keep the sample short; in real code the price rule belongs in the Model.

**The command:** pay is marked async because placing an order takes time. It first shows Paying..., then waits at the await line without freezing the screen, then chooses the final message.

**The template:** the number part of v-model.number asks Vue to convert the typed text into a number. The double braces show a value. The click attribute calls pay when the button is pressed.

## Error handling and testing

Treat an error as screen state. The ViewModel catches a failed call and sets an error property, and the View shows it. In the example above, a network error that throws is not caught yet, so real code needs a try and catch around the call.

Because the ViewModel has no screen references, a test creates it, sets quantity to 3, and checks that total is 1350. No browser or phone is needed.

**A safer version of the command:** the code below handles the thrown error and blocks a second press. It has also not been run here.

```javascript
const isPaying = ref(false)
async function pay() {
  if (isPaying.value || quantity.value < 1) return
  isPaying.value = true
  try {
    const ok = await placeOrder(quantity.value)
    status.value = ok ? 'Order placed' : 'Payment failed'
  } catch (error) {
    status.value = 'Network problem, please check your order'
  } finally {
    isPaying.value = false
  }
}
```

**What the new lines do:** the first line inside the function stops a repeated or invalid request. The try block holds the risky call. The catch block turns a thrown error into a message the user can read. The finally block runs in both cases, so the button never stays locked. The template would add :disabled="isPaying" to the button.

**Why the message is careful:** after a network error you do not know whether the server received the order, so the screen should not claim that payment failed.

**What to test:** the total for a normal quantity, a quantity of zero, a successful order, a refused order, a thrown error, and a second press while the first is still running. Replace placeOrder with a fake that returns or throws what each test needs.

## Going deeper

- **One-way and two-way binding:** one-way suits values the user only reads. Two-way suits input fields. Using two-way everywhere makes it hard to see who changed a value.
- **Leaks:** if a View is removed but its subscription remains, memory is not released. Unsubscribe, or use the framework's lifecycle tools.
- **Large screens:** split one huge ViewModel into smaller ones, one for each part of the screen.

**Where state should live:** state used by one screen belongs in that screen's ViewModel. State shared by many screens, such as the signed-in user or the cart, belongs in a shared store or service that several ViewModels read.

**One-time events:** a message such as "show a popup once" does not fit well as ordinary state, because it may appear again when the screen is rebuilt. Frameworks offer event streams or require you to clear the value after showing it.

**Screen rebuilds:** on Android, rotating the phone recreates the screen, while the Jetpack ViewModel survives it. It does not survive the system ending the whole process, so important input must also be saved.

**Performance:** a computed value is cached, but a very long bound list still costs time. Show only the visible rows and give each row a stable key.

## Common beginner mistakes

| Mistake | Better approach |
|---|---|
| The ViewModel changes a button or label directly | Change a property and let binding update the screen |
| Business rules are written in the ViewModel | Keep them in the Model |
| The screen calculates values in its markup | Prepare the value in the ViewModel |
| One ViewModel serves the whole application | Give each screen or section its own |

**Why these happen:** touching the screen directly feels quicker for one label, but then two things control it and the next binding update may overwrite your change. Rules placed in the ViewModel get copied into the next screen and slowly differ. A single giant ViewModel makes every change risky because everything can affect everything.

**An early warning sign:** if a test of one screen feature needs ten unrelated fake objects, the ViewModel is doing too much.

## MVVM and its close relatives

| Pattern | Who updates the screen | Best suited to |
|---|---|---|
| MVC | The view is rendered after the controller picks it | Server web applications |
| MVP | The presenter calls the view's methods | Screens needing explicit control |
| MVVM | Data binding | Rich, changing screens |

**The same task in three patterns:** when the quantity changes, an MVC web application sends a request and the controller picks a view to render. In MVP the view tells the presenter, and the presenter calls a method such as showTotal on the view. In MVVM the property changes and the binding updates the label.

**A newer relative:** MVI keeps one state object that is replaced, never edited, in response to user intents. It is the next-but-one pattern in the original list.

## When to use it and trade-offs

Use it when the screen has much changing state and your framework supports binding. Avoid it for a static page or a tiny form, where the extra layer gives little.

| Strength | Cost |
|---|---|
| Far less copying code | Broken bindings can be hard to debug |
| Screen logic is testable without a screen | One more layer to learn |
| View and logic can change separately | Subscriptions can cost memory |

**Reading the trade-off:** the saving grows with the number of elements that must stay in step. On a login screen with two fields the saving is small. On an order screen where quantity, discount, delivery and payment affect each other it is large.

**A cost people forget:** the team must understand when the framework notices a change and when it does not. For example, changing something the framework is not watching produces no screen update and no error.

## Questions an interviewer may ask

### How is MVVM different from MVC?

In web MVC a controller receives each request and chooses a view. In MVVM the screen stays alive and binding keeps it in step with the ViewModel.

### Why must the ViewModel not know the View?

So that it can be tested alone and reused by a different screen.

### Does MVVM replace layered architecture?

No. MVVM organises the user interface. The Model behind it can still be divided into services, repositories and a database layer.

### Can the View contain any code at all?

Yes, purely visual behaviour is fine. Decisions about business or screen state belong elsewhere.

### Why not use two-way binding for everything?

Because values can then change from several places, and finding the cause of a wrong value becomes harder.

## Check yourself

- Where should the price calculation rule live?
- Which feature updates the label when a property changes?

**Answers:** 1. In the Model. 2. Data binding.

Source: written in the agent's own words from general knowledge of the pattern (John Gossman, 2005; Martin Fowler, Presentation Model), following the MVVM outline in the original patterns tab.
