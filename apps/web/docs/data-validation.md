# Data Validation Documentation

## Validation Strategy

The application implements a two-layer validation approach:
1. **Client-side validation** - Immediate user feedback and UX optimization
2. **Server-side validation** - Security and data integrity enforcement

## Backend Validation Requirements

### Input Validation Rules

#### User Registration/Profile
```json
{
  "email": {
    "required": true,
    "format": "email",
    "maxLength": 255,
    "unique": true
  },
  "password": {
    "required": true,
    "minLength": 8,
    "maxLength": 128,
    "pattern": "^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d)(?=.*[@$!%*?&])[A-Za-z\\d@$!%*?&]",
    "description": "Must contain uppercase, lowercase, number, and special character"
  },
  "firstName": {
    "required": true,
    "minLength": 2,
    "maxLength": 50,
    "pattern": "^[a-zA-Z\\s'-]+$"
  },
  "lastName": {
    "required": true,
    "minLength": 2,
    "maxLength": 50,
    "pattern": "^[a-zA-Z\\s'-]+$"
  },
  "phone": {
    "required": false,
    "pattern": "^\\+?[1-9]\\d{1,14}$",
    "description": "International phone number format"
  },
  "dateOfBirth": {
    "required": false,
    "format": "date",
    "min": "1900-01-01",
    "max": "today-13years"
  }
}
```

#### Product Management
```json
{
  "name": {
    "required": true,
    "minLength": 3,
    "maxLength": 200,
    "trim": true
  },
  "description": {
    "required": true,
    "minLength": 10,
    "maxLength": 5000,
    "trim": true
  },
  "price": {
    "required": true,
    "type": "number",
    "min": 0.01,
    "max": 999999.99,
    "precision": 2
  },
  "originalPrice": {
    "required": false,
    "type": "number",
    "min": 0.01,
    "max": 999999.99,
    "precision": 2,
    "greaterThan": "price"
  },
  "sku": {
    "required": true,
    "minLength": 6,
    "maxLength": 20,
    "pattern": "^[A-Z0-9\\-]+$",
    "unique": true
  },
  "stock": {
    "required": true,
    "type": "integer",
    "min": 0,
    "max": 999999
  },
  "categoryId": {
    "required": true,
    "type": "uuid",
    "exists": "categories.id"
  },
  "brand": {
    "required": false,
    "minLength": 2,
    "maxLength": 50,
    "trim": true
  },
  "tags": {
    "required": false,
    "type": "array",
    "maxItems": 10,
    "items": {
      "type": "string",
      "minLength": 2,
      "maxLength": 30
    }
  },
  "specifications": {
    "required": false,
    "type": "object",
    "maxProperties": 20,
    "additionalProperties": {
      "type": "string",
      "maxLength": 200
    }
  }
}
```

#### Order Processing
```json
{
  "items": {
    "required": true,
    "type": "array",
    "minItems": 1,
    "maxItems": 50,
    "items": {
      "type": "object",
      "properties": {
        "productId": {
          "required": true,
          "type": "uuid",
          "exists": "products.id"
        },
        "variantId": {
          "required": false,
          "type": "uuid",
          "exists": "product_variants.id"
        },
        "quantity": {
          "required": true,
          "type": "integer",
          "min": 1,
          "max": 100
        }
      }
    }
  },
  "shippingAddress": {
    "required": true,
    "type": "object",
    "properties": {
      "street": {
        "required": true,
        "minLength": 5,
        "maxLength": 200
      },
      "city": {
        "required": true,
        "minLength": 2,
        "maxLength": 100
      },
      "state": {
        "required": true,
        "minLength": 2,
        "maxLength": 100
      },
      "zipCode": {
        "required": true,
        "pattern": "^[0-9]{5}(-[0-9]{4})?$"
      },
      "country": {
        "required": true,
        "enum": ["US", "CA", "MX"]
      }
    }
  },
  "paymentMethod": {
    "required": true,
    "type": "object",
    "properties": {
      "type": {
        "required": true,
        "enum": ["credit_card", "paypal", "stripe"]
      },
      "token": {
        "required": true,
        "minLength": 10,
        "maxLength": 500
      }
    }
  }
}
```

#### Search and Filtering
```json
{
  "search": {
    "required": false,
    "minLength": 2,
    "maxLength": 100,
    "sanitize": true
  },
  "category": {
    "required": false,
    "type": "uuid"
  },
  "minPrice": {
    "required": false,
    "type": "number",
    "min": 0,
    "max": 999999.99
  },
  "maxPrice": {
    "required": false,
    "type": "number",
    "min": 0,
    "max": 999999.99,
    "greaterThan": "minPrice"
  },
  "sortBy": {
    "required": false,
    "enum": ["name", "price", "rating", "createdAt"]
  },
  "sortOrder": {
    "required": false,
    "enum": ["asc", "desc"]
  },
  "page": {
    "required": false,
    "type": "integer",
    "min": 1,
    "max": 1000,
    "default": 1
  },
  "limit": {
    "required": false,
    "type": "integer",
    "min": 1,
    "max": 100,
    "default": 20
  }
}
```

### File Upload Validation

#### Product Images
```json
{
  "images": {
    "required": false,
    "type": "array",
    "maxItems": 10,
    "items": {
      "type": "file",
      "maxSize": "5MB",
      "allowedTypes": ["image/jpeg", "image/png", "image/webp"],
      "dimensions": {
        "minWidth": 300,
        "minHeight": 300,
        "maxWidth": 4000,
        "maxHeight": 4000
      }
    }
  }
}
```

#### User Avatars
```json
{
  "avatar": {
    "required": false,
    "type": "file",
    "maxSize": "2MB",
    "allowedTypes": ["image/jpeg", "image/png"],
    "dimensions": {
      "minWidth": 100,
      "minHeight": 100,
      "maxWidth": 1000,
      "maxHeight": 1000
    }
  }
}
```

### Validation Error Response Format

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "validationErrors": [
      {
        "field": "email",
        "code": "INVALID_FORMAT",
        "message": "Please enter a valid email address",
        "value": "invalid-email"
      },
      {
        "field": "password",
        "code": "TOO_WEAK",
        "message": "Password must contain at least 8 characters with uppercase, lowercase, number, and special character",
        "requirements": {
          "minLength": 8,
          "requireUppercase": true,
          "requireLowercase": true,
          "requireNumber": true,
          "requireSpecial": true
        }
      },
      {
        "field": "price",
        "code": "OUT_OF_RANGE",
        "message": "Price must be between $0.01 and $999,999.99",
        "min": 0.01,
        "max": 999999.99
      }
    ]
  }
}
```

## Frontend Validation Implementation

### Validation Utilities

```typescript
// src/utils/validation.ts

export interface ValidationRule {
  required?: boolean;
  minLength?: number;
  maxLength?: number;
  min?: number;
  max?: number;
  pattern?: RegExp;
  format?: 'email' | 'phone' | 'url' | 'date';
  custom?: (value: any) => string | null;
}

export interface ValidationError {
  field: string;
  message: string;
  code: string;
}

export const validators = {
  email: (value: string): string | null => {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(value)) {
      return 'Please enter a valid email address';
    }
    return null;
  },

  password: (value: string): string | null => {
    if (value.length < 8) {
      return 'Password must be at least 8 characters long';
    }
    if (!/(?=.*[a-z])/.test(value)) {
      return 'Password must contain at least one lowercase letter';
    }
    if (!/(?=.*[A-Z])/.test(value)) {
      return 'Password must contain at least one uppercase letter';
    }
    if (!/(?=.*\d)/.test(value)) {
      return 'Password must contain at least one number';
    }
    if (!/(?=.*[@$!%*?&])/.test(value)) {
      return 'Password must contain at least one special character';
    }
    return null;
  },

  phone: (value: string): string | null => {
    const phoneRegex = /^\+?[1-9]\d{1,14}$/;
    if (!phoneRegex.test(value.replace(/\s/g, ''))) {
      return 'Please enter a valid phone number';
    }
    return null;
  },

  price: (value: number): string | null => {
    if (value < 0.01) {
      return 'Price must be at least $0.01';
    }
    if (value > 999999.99) {
      return 'Price cannot exceed $999,999.99';
    }
    if (!/^\d+(\.\d{1,2})?$/.test(value.toString())) {
      return 'Price can have at most 2 decimal places';
    }
    return null;
  },

  sku: (value: string): string | null => {
    if (value.length < 6 || value.length > 20) {
      return 'SKU must be between 6 and 20 characters';
    }
    if (!/^[A-Z0-9\-]+$/.test(value)) {
      return 'SKU can only contain uppercase letters, numbers, and hyphens';
    }
    return null;
  },

  zipCode: (value: string): string | null => {
    const zipRegex = /^[0-9]{5}(-[0-9]{4})?$/;
    if (!zipRegex.test(value)) {
      return 'Please enter a valid ZIP code (12345 or 12345-6789)';
    }
    return null;
  }
};

export const validateField = (value: any, rules: ValidationRule): string | null => {
  // Required check
  if (rules.required && (!value || (typeof value === 'string' && !value.trim()))) {
    return 'This field is required';
  }

  // Skip other validations if value is empty and not required
  if (!value || (typeof value === 'string' && !value.trim())) {
    return null;
  }

  // String length validations
  if (typeof value === 'string') {
    if (rules.minLength && value.length < rules.minLength) {
      return `Must be at least ${rules.minLength} characters long`;
    }
    if (rules.maxLength && value.length > rules.maxLength) {
      return `Must be no more than ${rules.maxLength} characters long`;
    }
  }

  // Number range validations
  if (typeof value === 'number') {
    if (rules.min !== undefined && value < rules.min) {
      return `Must be at least ${rules.min}`;
    }
    if (rules.max !== undefined && value > rules.max) {
      return `Must be no more than ${rules.max}`;
    }
  }

  // Pattern validation
  if (rules.pattern && !rules.pattern.test(String(value))) {
    return 'Invalid format';
  }

  // Format validation
  if (rules.format) {
    switch (rules.format) {
      case 'email':
        return validators.email(value);
      case 'phone':
        return validators.phone(value);
      case 'date':
        if (isNaN(Date.parse(value))) {
          return 'Please enter a valid date';
        }
        break;
      case 'url':
        try {
          new URL(value);
        } catch {
          return 'Please enter a valid URL';
        }
        break;
    }
  }

  // Custom validation
  if (rules.custom) {
    return rules.custom(value);
  }

  return null;
};
```

### Form Validation Hook

```typescript
// src/hooks/useFormValidation.ts

interface ValidationSchema {
  [field: string]: ValidationRule;
}

interface FormState<T> {
  values: T;
  errors: Partial<Record<keyof T, string>>;
  touched: Partial<Record<keyof T, boolean>>;
  isValid: boolean;
  isSubmitting: boolean;
}

export const useFormValidation = <T extends Record<string, any>>(
  initialValues: T,
  validationSchema: ValidationSchema
) => {
  const [state, setState] = useState<FormState<T>>({
    values: initialValues,
    errors: {},
    touched: {},
    isValid: false,
    isSubmitting: false
  });

  const validateField = useCallback((field: keyof T, value: any): string | null => {
    const rules = validationSchema[field as string];
    if (!rules) return null;

    return validateField(value, rules);
  }, [validationSchema]);

  const validateForm = useCallback((): boolean => {
    const errors: Partial<Record<keyof T, string>> = {};
    let isValid = true;

    Object.keys(validationSchema).forEach(field => {
      const error = validateField(field as keyof T, state.values[field]);
      if (error) {
        errors[field as keyof T] = error;
        isValid = false;
      }
    });

    setState(prev => ({ ...prev, errors, isValid }));
    return isValid;
  }, [state.values, validateField]);

  const setFieldValue = useCallback((field: keyof T, value: any) => {
    setState(prev => {
      const newValues = { ...prev.values, [field]: value };
      const error = validateField(field, value);
      const newErrors = { ...prev.errors };
      
      if (error) {
        newErrors[field] = error;
      } else {
        delete newErrors[field];
      }

      return {
        ...prev,
        values: newValues,
        errors: newErrors,
        isValid: Object.keys(newErrors).length === 0
      };
    });
  }, [validateField]);

  const setFieldTouched = useCallback((field: keyof T, touched = true) => {
    setState(prev => ({
      ...prev,
      touched: { ...prev.touched, [field]: touched }
    }));
  }, []);

  const handleBlur = useCallback((field: keyof T) => {
    setFieldTouched(field, true);
    const error = validateField(field, state.values[field]);
    setState(prev => ({
      ...prev,
      errors: { ...prev.errors, [field]: error || undefined }
    }));
  }, [validateField, state.values, setFieldTouched]);

  const handleSubmit = useCallback(async (
    onSubmit: (values: T) => Promise<void> | void
  ) => {
    setState(prev => ({ ...prev, isSubmitting: true }));

    const isValid = validateForm();
    if (!isValid) {
      setState(prev => ({ ...prev, isSubmitting: false }));
      return;
    }

    try {
      await onSubmit(state.values);
    } catch (error) {
      console.error('Form submission error:', error);
    } finally {
      setState(prev => ({ ...prev, isSubmitting: false }));
    }
  }, [state.values, validateForm]);

  const reset = useCallback(() => {
    setState({
      values: initialValues,
      errors: {},
      touched: {},
      isValid: false,
      isSubmitting: false
    });
  }, [initialValues]);

  return {
    values: state.values,
    errors: state.errors,
    touched: state.touched,
    isValid: state.isValid,
    isSubmitting: state.isSubmitting,
    setFieldValue,
    setFieldTouched,
    handleBlur,
    handleSubmit,
    validateForm,
    reset
  };
};
```

### Form Component Example

```typescript
// Example: Product form with validation
const ProductForm = ({ product, onSubmit }: ProductFormProps) => {
  const validationSchema: ValidationSchema = {
    name: {
      required: true,
      minLength: 3,
      maxLength: 200
    },
    description: {
      required: true,
      minLength: 10,
      maxLength: 5000
    },
    price: {
      required: true,
      min: 0.01,
      max: 999999.99,
      custom: validators.price
    },
    sku: {
      required: true,
      custom: validators.sku
    },
    stock: {
      required: true,
      min: 0
    },
    categoryId: {
      required: true
    }
  };

  const {
    values,
    errors,
    touched,
    isValid,
    isSubmitting,
    setFieldValue,
    handleBlur,
    handleSubmit
  } = useFormValidation(
    product || {
      name: '',
      description: '',
      price: 0,
      sku: '',
      stock: 0,
      categoryId: ''
    },
    validationSchema
  );

  return (
    <form onSubmit={(e) => {
      e.preventDefault();
      handleSubmit(onSubmit);
    }}>
      <Input
        label="Product Name"
        name="name"
        value={values.name}
        onChange={(e) => setFieldValue('name', e.target.value)}
        onBlur={() => handleBlur('name')}
        error={touched.name ? errors.name : undefined}
        required
      />

      <TextArea
        label="Description"
        name="description"
        value={values.description}
        onChange={(e) => setFieldValue('description', e.target.value)}
        onBlur={() => handleBlur('description')}
        error={touched.description ? errors.description : undefined}
        required
      />

      <Input
        label="Price"
        name="price"
        type="number"
        step="0.01"
        value={values.price}
        onChange={(e) => setFieldValue('price', parseFloat(e.target.value))}
        onBlur={() => handleBlur('price')}
        error={touched.price ? errors.price : undefined}
        required
      />

      <Input
        label="SKU"
        name="sku"
        value={values.sku}
        onChange={(e) => setFieldValue('sku', e.target.value.toUpperCase())}
        onBlur={() => handleBlur('sku')}
        error={touched.sku ? errors.sku : undefined}
        placeholder="ABC123"
        required
      />

      <Button
        type="submit"
        disabled={!isValid || isSubmitting}
        loading={isSubmitting}
      >
        {product ? 'Update Product' : 'Create Product'}
      </Button>
    </form>
  );
};
```

### Real-time Validation Components

```typescript
// Enhanced Input component with validation
interface ValidatedInputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  validationRules?: ValidationRule;
  validateOnChange?: boolean;
  validateOnBlur?: boolean;
}

const ValidatedInput: React.FC<ValidatedInputProps> = ({
  label,
  error,
  validationRules,
  validateOnChange = false,
  validateOnBlur = true,
  onChange,
  onBlur,
  className,
  ...props
}) => {
  const [localError, setLocalError] = useState<string | null>(null);
  const [isTouched, setIsTouched] = useState(false);

  const validate = useCallback((value: string) => {
    if (!validationRules) return null;
    return validateField(value, validationRules);
  }, [validationRules]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    
    if (validateOnChange && isTouched) {
      setLocalError(validate(value));
    }
    
    onChange?.(e);
  };

  const handleBlur = (e: React.FocusEvent<HTMLInputElement>) => {
    setIsTouched(true);
    
    if (validateOnBlur) {
      setLocalError(validate(e.target.value));
    }
    
    onBlur?.(e);
  };

  const displayError = error || localError;

  return (
    <div className="form-field">
      {label && (
        <label className="form-label">
          {label}
          {validationRules?.required && <span className="required">*</span>}
        </label>
      )}
      
      <input
        {...props}
        onChange={handleChange}
        onBlur={handleBlur}
        className={`form-input ${displayError ? 'error' : ''} ${className || ''}`}
        aria-invalid={!!displayError}
        aria-describedby={displayError ? `${props.name}-error` : undefined}
      />
      
      {displayError && (
        <div
          id={`${props.name}-error`}
          className="form-error"
          role="alert"
        >
          {displayError}
        </div>
      )}
    </div>
  );
};
```

### Sanitization Utilities

```typescript
// src/utils/sanitization.ts

export const sanitizers = {
  html: (input: string): string => {
    return input
      .replace(/[<>]/g, '')
      .trim();
  },

  search: (input: string): string => {
    return input
      .replace(/[<>\"'&]/g, '')
      .trim()
      .substring(0, 100);
  },

  alphanumeric: (input: string): string => {
    return input.replace(/[^a-zA-Z0-9]/g, '');
  },

  phone: (input: string): string => {
    return input.replace(/[^\d+\-\s()]/g, '');
  },

  price: (input: string): number => {
    const cleaned = input.replace(/[^0-9.]/g, '');
    const parsed = parseFloat(cleaned);
    return isNaN(parsed) ? 0 : Math.round(parsed * 100) / 100;
  }
};

// Auto-sanitization hook
export const useSanitizedInput = (
  sanitizer: (input: string) => string | number
) => {
  return useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const sanitized = sanitizer(e.target.value);
    if (typeof sanitized === 'string') {
      e.target.value = sanitized;
    }
  }, [sanitizer]);
};
```

This validation system ensures data integrity while providing excellent user experience with real-time feedback and clear error messages.