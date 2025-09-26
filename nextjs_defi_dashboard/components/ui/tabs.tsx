import * as React from "react"
import { cn } from "@/lib/utils"

interface TabsProps extends Omit<React.HTMLAttributes<HTMLDivElement>, 'defaultValue' | 'onValueChange'> {
  defaultValue?: string
  value?: string
  onValueChange?: (value: string) => void
}

const Tabs = React.forwardRef<HTMLDivElement, TabsProps>(
  ({ className, defaultValue, value, onValueChange, children, ...props }, ref) => {
  const [internalValue, setInternalValue] = React.useState(defaultValue || "")
  const currentValue = value !== undefined ? value : internalValue

  const handleValueChange = (newValue: string) => {
    if (value === undefined) {
      setInternalValue(newValue)
    }
    onValueChange?.(newValue)
  }

  // Filter out custom props that shouldn't be passed to DOM
  const divProps = props;
  
  return (
    <div
      ref={ref}
      className={cn("w-full", className)}
      {...divProps}
    >
      {React.Children.map(children, (child) => {
        if (React.isValidElement(child)) {
          return React.cloneElement(child as React.ReactElement<{value?: string; onValueChange?: (value: string) => void}>, {
            value: currentValue,
            onValueChange: handleValueChange,
          })
        }
        return child
      })}
    </div>
  )
})
Tabs.displayName = "Tabs"

interface TabsListProps extends Omit<React.HTMLAttributes<HTMLDivElement>, 'onValueChange'> {
  value?: string
  onValueChange?: (value: string) => void
}

const TabsList = React.forwardRef<HTMLDivElement, TabsListProps>(
  ({ className, value, onValueChange, children, ...props }, ref) => {
  const divProps = props;
  return (
  <div
    ref={ref}
    className={cn(
      "inline-flex h-9 items-center justify-center rounded-lg bg-slate-100 p-1 text-slate-500 dark:bg-slate-800 dark:text-slate-400",
      className
    )}
    {...divProps}
  >
    {React.Children.map(children, (child) => {
      if (React.isValidElement(child)) {
        return React.cloneElement(child as React.ReactElement<{value?: string; onValueChange?: (value: string) => void}>, {
          value,
          onValueChange,
        })
      }
      return child
    })}
  </div>
  )
})
TabsList.displayName = "TabsList"

interface TabsTriggerProps extends Omit<React.ButtonHTMLAttributes<HTMLButtonElement>, 'value' | 'onValueChange'> {
  value: string
  parentValue?: string
  onValueChange?: (value: string) => void
}

const TabsTrigger = React.forwardRef<HTMLButtonElement, TabsTriggerProps>(
  ({ className, value, parentValue, onValueChange, ...props }, ref) => {
  const buttonProps = props;
  return (
  <button
    ref={ref}
    className={cn(
      "inline-flex items-center justify-center whitespace-nowrap rounded-md px-3 py-1 text-sm font-medium ring-offset-white transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-slate-950 focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 dark:ring-offset-slate-950 dark:focus-visible:ring-slate-300",
      parentValue === value
        ? "bg-white text-slate-950 shadow dark:bg-slate-950 dark:text-slate-50"
        : "hover:bg-white/50 hover:text-slate-950 dark:hover:bg-slate-950/50 dark:hover:text-slate-50",
      className
    )}
    onClick={() => onValueChange?.(value)}
    {...buttonProps}
  />
  )
})
TabsTrigger.displayName = "TabsTrigger"

const TabsContent = React.forwardRef<
  HTMLDivElement,
  React.HTMLAttributes<HTMLDivElement> & {
    value: string
    parentValue?: string
  }
>(({ className, value, parentValue, ...props }, ref) => (
  <div
    ref={ref}
    className={cn(
      "mt-2 ring-offset-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-slate-950 focus-visible:ring-offset-2 dark:ring-offset-slate-950 dark:focus-visible:ring-slate-300",
      parentValue === value ? "block" : "hidden",
      className
    )}
    {...props}
  />
))
TabsContent.displayName = "TabsContent"

export { Tabs, TabsList, TabsTrigger, TabsContent }
