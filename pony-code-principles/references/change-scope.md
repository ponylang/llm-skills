# Deciding what belongs in a change

Apply the [engineering principles](../SKILL.md#implementing-a-design) when deciding which code belongs in a fix. Use `pony-debug` to establish the cause and its reach before setting the scope. Cover every place the cause affects. Leave changes that need a different justification out of the fix.
