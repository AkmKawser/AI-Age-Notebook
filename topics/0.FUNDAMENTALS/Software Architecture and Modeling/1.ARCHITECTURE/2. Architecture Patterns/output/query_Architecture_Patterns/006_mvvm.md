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

## Before you start: the basics

- **Screen state:** everything the screen currently shows, such as the typed name, a total or a loading spinner.
- **Property:** a named value on an object, such as total.
- **Observable:** a value that tells its listeners when it changes.
- **Data binding:** a declared link between a screen element and a property, so that a change on one side appears on the other.
- **Command:** an action the screen can trigger, such as Submit.

## What MVVM means

MVVM stands for Model, View, ViewModel. The Model holds the data and business rules. The View is the screen. The ViewModel is a model of the screen: it holds what the screen should show and what the user can do, written without any reference to buttons or text boxes.

John Gossman of Microsoft described the pattern in 2005 for WPF. It builds on the Presentation Model idea described by Martin Fowler.

## The problem it solves

Imagine a checkout screen with a quantity box, a total label and a Pay button. Without binding, you write code that reads the box, calculates the total, writes the label, and enables or disables the button.

Each new element adds more copying code. Sooner or later one path forgets to update one label, and the screen shows a total that is not true. The code is also hard to test, because every check needs a real screen.

With MVVM you declare once that the label shows the total property. When the quantity changes, the total changes, and the screen follows without any copying code from you.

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

## What happens inside the framework

When the screen is created, the framework reads each binding and subscribes to the property behind it. When a property changes, it announces the change, and the framework updates only the screen elements subscribed to it. In the other direction, the framework listens to input events and writes the new value into the property.

You do not write this plumbing. That is the benefit, and also why a broken binding can be hard to trace.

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

## Error handling and testing

Treat an error as screen state. The ViewModel catches a failed call and sets an error property, and the View shows it. In the example above, a network error that throws is not caught yet, so real code needs a try and catch around the call.

Because the ViewModel has no screen references, a test creates it, sets quantity to 3, and checks that total is 1350. No browser or phone is needed.

## Going deeper

- **One-way and two-way binding:** one-way suits values the user only reads. Two-way suits input fields. Using two-way everywhere makes it hard to see who changed a value.
- **Leaks:** if a View is removed but its subscription remains, memory is not released. Unsubscribe, or use the framework's lifecycle tools.
- **Large screens:** split one huge ViewModel into smaller ones, one for each part of the screen.

## Common beginner mistakes

| Mistake | Better approach |
|---|---|
| The ViewModel changes a button or label directly | Change a property and let binding update the screen |
| Business rules are written in the ViewModel | Keep them in the Model |
| The screen calculates values in its markup | Prepare the value in the ViewModel |
| One ViewModel serves the whole application | Give each screen or section its own |

## MVVM and its close relatives

| Pattern | Who updates the screen | Best suited to |
|---|---|---|
| MVC | The view is rendered after the controller picks it | Server web applications |
| MVP | The presenter calls the view's methods | Screens needing explicit control |
| MVVM | Data binding | Rich, changing screens |

## When to use it and trade-offs

Use it when the screen has much changing state and your framework supports binding. Avoid it for a static page or a tiny form, where the extra layer gives little.

| Strength | Cost |
|---|---|
| Far less copying code | Broken bindings can be hard to debug |
| Screen logic is testable without a screen | One more layer to learn |
| View and logic can change separately | Subscriptions can cost memory |

## Questions an interviewer may ask

### How is MVVM different from MVC?

In web MVC a controller receives each request and chooses a view. In MVVM the screen stays alive and binding keeps it in step with the ViewModel.

### Why must the ViewModel not know the View?

So that it can be tested alone and reused by a different screen.

## Check yourself

- Where should the price calculation rule live?
- Which feature updates the label when a property changes?

**Answers:** 1. In the Model. 2. Data binding.

Source: written in the agent's own words from general knowledge of the pattern (John Gossman, 2005; Martin Fowler, Presentation Model), following the MVVM outline in the original patterns tab.
